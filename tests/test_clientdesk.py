from __future__ import annotations

from datetime import timedelta
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Ticket, utcnow
from app.services.ai_engine import analyze_complaint
from tests.conftest import get_auth_headers


def test_health_and_frontend_served(client: TestClient):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    home = client.get("/")
    assert home.status_code == 200
    assert "ClientDesk" in home.text


def test_auth_login_and_rbac(client: TestClient):
    # Unauthenticated access rejected
    assert client.get("/api/tickets").status_code == 401

    # Invalid credentials rejected
    bad = client.post("/api/auth/login", json={"email": "admin@clientdesk.io", "password": "wrong"})
    assert bad.status_code == 401

    # Staff cannot access admin-only staff creation or manager audit logs
    staff_headers = get_auth_headers(client, "priya@clientdesk.io", "staff123")
    assert client.get("/api/dashboard/audit-logs", headers=staff_headers).status_code == 403
    assert client.post(
        "/api/auth/users",
        headers=staff_headers,
        json={"full_name": "Test User", "email": "t@clientdesk.io", "password": "password123", "role": "staff"},
    ).status_code == 403

    # Admin can create a new staff member
    admin_headers = get_auth_headers(client, "admin@clientdesk.io", "admin123")
    created = client.post(
        "/api/auth/users",
        headers=admin_headers,
        json={
            "full_name": "Kiran Rao",
            "email": "kiran@clientdesk.io",
            "password": "password123",
            "role": "staff",
            "department": "Technical Support",
        },
    )
    assert created.status_code == 201
    assert created.json()["email"] == "kiran@clientdesk.io"


def test_ai_rule_fallback_classification(client: TestClient):
    headers = get_auth_headers(client, "manager@clientdesk.io", "manager123")

    # Outage complaint
    res = client.post(
        "/api/tickets/analyze-preview",
        headers=headers,
        json={
            "subject": "Internet is down in our entire area",
            "description": "Several neighbours are facing the same issue. Complete outage since morning.",
            "area": "Sector 14",
            "channel": "WhatsApp",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["category"] == "Service Outage"
    assert data["priority"] == "Critical"
    assert data["sentiment"] == "Negative"
    assert data["is_outage_suspected"] is True
    assert data["analysis_source"] == "rule_based_fallback"
    assert len(data["similar_tickets"]) >= 1

    # Billing complaint
    bill = client.post(
        "/api/tickets/analyze-preview",
        headers=headers,
        json={
            "subject": "Double charged on monthly bill",
            "description": "I was overcharged Rs. 1500 on my invoice. Please issue a refund.",
            "area": "Central Zone",
            "channel": "Email",
        },
    )
    assert bill.status_code == 200
    assert bill.json()["category"] == "Billing"


def test_groq_integration_and_failure_fallback(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "gsk-fake-key-for-unit-test")
    get_settings.cache_clear()

    mock_resp = MagicMock()
    mock_resp.raise_for_status.return_value = None
    mock_resp.json.return_value = {
        "choices": [
            {
                "message": {
                    "content": (
                        '{"category":"Technical","priority":"High","sentiment":"Negative",'
                        '"summary":"Customer fiber line down before office meeting.",'
                        '"is_outage_suspected":false,'
                        '"extracted_entities":{"area":"North Park","devices_mentioned":["router"]},'
                        '"suggested_response":"Sorry for the disruption, checking your line now.",'
                        '"confidence":0.93}'
                    )
                }
            }
        ]
    }

    with patch("app.services.ai_engine.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.post.return_value = mock_resp
        out = analyze_complaint(
            "No internet",
            "My internet stopped working since morning.",
            area="North Park",
            channel="Phone",
        )
        assert out.analysis_source == "groq"
        assert out.category == "Technical"
        assert out.priority == "High"
        assert out.confidence == 0.93

    # Simulate Groq timeout/error -> graceful fallback
    with patch("app.services.ai_engine.httpx.Client") as mock_client:
        mock_client.return_value.__enter__.return_value.post.side_effect = RuntimeError("timeout")
        out = analyze_complaint(
            "Double charged on bill",
            "I was charged twice on my invoice.",
            area="Central Zone",
            channel="Email",
        )
        assert out.analysis_source == "rule_based_fallback"
        assert out.category == "Billing"
        assert out.fallback_reason is not None

    get_settings.cache_clear()


def test_ticket_creation_outage_grouping_and_lifecycle(client: TestClient):
    headers = get_auth_headers(client, "manager@clientdesk.io", "manager123")

    # Create two similar complaints in Oak Ridge -> should detect & group outage
    t1 = client.post(
        "/api/tickets",
        headers=headers,
        json={
            "customer_name": "Alice Tester",
            "customer_phone": "+91-90000-00001",
            "channel": "Phone",
            "area": "Oak Ridge",
            "subject": "Fiber internet completely down in Oak Ridge",
            "description": "No internet connection since morning, red LOS light on router.",
        },
    )
    assert t1.status_code == 201
    t1_data = t1.json()
    assert t1_data["ticket_code"].startswith("CD-")
    assert t1_data["sla_record"] is not None
    assert t1_data["assigned_to_id"] is not None

    t2 = client.post(
        "/api/tickets",
        headers=headers,
        json={
            "customer_name": "Bob Tester",
            "customer_phone": "+91-90000-00002",
            "channel": "WhatsApp",
            "area": "Oak Ridge",
            "subject": "Fiber internet completely down in Oak Ridge",
            "description": "No internet connection since morning, red LOS light on router in Oak Ridge.",
        },
    )
    assert t2.status_code == 201
    t2_data = t2.json()
    assert t2_data["issue_group_id"] is not None
    assert t2_data["is_outage_suspected"] is True
    assert t2_data["priority"] == "Critical"
    assert t2_data["similarity_score"] is not None

    # Resolve the entire issue group and confirm linked tickets resolve
    group_id = t2_data["issue_group_id"]
    resolved_group = client.patch(
        f"/api/issues/{group_id}",
        headers=headers,
        json={"status": "Resolved", "resolve_linked_tickets": True},
    )
    assert resolved_group.status_code == 200
    assert resolved_group.json()["open_ticket_count"] == 0

    # Verify public tracker works without auth
    pub = client.get(f"/api/public/track?ticket_code={t1_data['ticket_code']}&phone_last4=0001")
    assert pub.status_code == 200
    assert pub.json()["status"] == "Resolved"

    # Wrong phone digits rejected
    bad_pub = client.get(f"/api/public/track?ticket_code={t1_data['ticket_code']}&phone_last4=9999")
    assert bad_pub.status_code == 403


def test_sla_sweep_escalates_overdue_ticket(client: TestClient, db_session: Session):
    headers = get_auth_headers(client, "manager@clientdesk.io", "manager123")

    # Backdate a non-escalated open ticket's SLA resolution deadline to trigger breach
    ticket = db_session.query(Ticket).filter(Ticket.ticket_code == "CD-1005").first()
    assert ticket is not None and ticket.sla_record is not None
    ticket.sla_record.resolution_due_at = utcnow() - timedelta(hours=2)
    ticket.sla_record.first_response_due_at = utcnow() - timedelta(hours=4)
    ticket.sla_record.status = "On Track"
    ticket.is_escalated = False
    db_session.commit()

    sweep = client.post("/api/dashboard/sla-sweep", headers=headers)
    assert sweep.status_code == 200
    assert sweep.json()["newly_breached"] >= 1
    assert sweep.json()["newly_escalated"] >= 1

    # Verify dashboard metrics reflect seeded + updated state
    metrics = client.get("/api/dashboard/metrics", headers=headers)
    assert metrics.status_code == 200
    assert metrics.json()["kpis"]["total_tickets"] >= 14
    assert metrics.json()["kpis"]["overdue_tickets"] >= 1
