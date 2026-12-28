from __future__ import annotations

import json
from datetime import timedelta

from sqlalchemy.orm import Session

from app.models import (
    Customer,
    IssueGroup,
    Notification,
    SLARecord,
    Ticket,
    TicketActivity,
    User,
    utcnow,
)
from app.security import hash_password
from app.services.ai_engine import analyze_with_rules
from app.services.workflow_engine import SLA_POLICIES


def seed_demo_data(db: Session) -> None:
    """Populate a realistic local ISP dataset when the database is empty."""
    if db.query(User).count() > 0:
        return

    now = utcnow()

    # 1. Staff accounts across departments & roles
    users = [
        User(
            full_name="Ananya Sharma",
            email="admin@clientdesk.io",
            password_hash=hash_password("admin123"),
            role="admin",
            department="Operations",
        ),
        User(
            full_name="Rohan Mehta",
            email="manager@clientdesk.io",
            password_hash=hash_password("manager123"),
            role="manager",
            department="Operations",
        ),
        User(
            full_name="Priya Nair",
            email="priya@clientdesk.io",
            password_hash=hash_password("staff123"),
            role="staff",
            department="Network Operations",
        ),
        User(
            full_name="Arjun Verma",
            email="arjun@clientdesk.io",
            password_hash=hash_password("staff123"),
            role="staff",
            department="Technical Support",
        ),
        User(
            full_name="Sneha Kulkarni",
            email="sneha@clientdesk.io",
            password_hash=hash_password("staff123"),
            role="staff",
            department="Billing & Accounts",
        ),
        User(
            full_name="Vikram Joshi",
            email="vikram@clientdesk.io",
            password_hash=hash_password("staff123"),
            role="staff",
            department="Field Operations",
        ),
    ]
    db.add_all(users)
    db.flush()

    admin, manager, netops, tech, billing, field = users

    # 2. Customers (realistic ISP customers across multiple areas)
    customers_data = [
        ("Aarav Patel", "aarav.patel@example.com", "+91-98201-44101", "ISP-1001", "Sector 14", "12 Maple Residency, Sector 14", "Fiber Pro 300"),
        ("Meera Iyer", "meera.iyer@example.com", "+91-98201-44102", "ISP-1002", "Sector 14", "45 Maple Residency, Sector 14", "Fiber Home 100"),
        ("Kabir Singh", "kabir.singh@example.com", "+91-98201-44103", "ISP-1003", "Sector 14", "8B Lotus Tower, Sector 14", "Business 500"),
        ("Neha Gupta", "neha.gupta@example.com", "+91-98201-44104", "ISP-1004", "Sector 14", "22 Cedar Lane, Sector 14", "Fiber Home 100"),
        ("Siddharth Rao", "sid.rao@example.com", "+91-98201-44105", "ISP-1005", "Green Valley", "Plot 19, Green Valley", "Fiber Pro 200"),
        ("Divya Menon", "divya.menon@example.com", "+91-98201-44106", "ISP-1006", "Green Valley", "7 Parkview Ave, Green Valley", "Fiber Home 100"),
        ("Rakesh Khanna", "rakesh.k@example.com", "+91-98201-44107", "ISP-1007", "North Park", "104 Crestview Apt, North Park", "Business 500"),
        ("Pooja Desai", "pooja.d@example.com", "+91-98201-44108", "ISP-1008", "Central Zone", "Shop 3, Market Plaza", "Fiber Home 150"),
        ("Karan Malhotra", "karan.m@example.com", "+91-98201-44109", "ISP-1009", "Lake View", "90 Marina Heights, Lake View", "Fiber Pro 300"),
        ("Tanya Kapoor", "tanya.k@example.com", "+91-98201-44110", "ISP-1010", "South City", "18 Horizon Villas, South City", "Fiber Home 100"),
    ]
    customers = [
        Customer(
            full_name=name,
            email=email,
            phone=phone,
            account_number=acc,
            area=area,
            address=addr,
            plan_name=plan,
        )
        for name, email, phone, acc, area, addr, plan in customers_data
    ]
    db.add_all(customers)
    db.flush()

    # 3. Issue Group representing an active Sector 14 area-wide fiber outage
    outage_group = IssueGroup(
        group_code="INC-101",
        title="Possible Area Outage — Sector 14",
        category="Service Outage",
        area="Sector 14",
        severity="Critical",
        status="Confirmed Outage",
        suspected_outage=True,
        summary="4 subscribers in Sector 14 reported complete fiber loss starting this morning. Suspected upstream distribution box cut near Maple Residency.",
        created_at=now - timedelta(hours=3, minutes=10),
        updated_at=now - timedelta(minutes=25),
    )
    db.add(outage_group)
    db.flush()

    # 4. Seed 14 realistic tickets spanning 6 days (Open, In Progress, Resolved, overdue, outage cluster)
    raw_tickets = [
        # (idx, customer, assignee, channel, area, subject, desc, status, hours_ago, fr_mins_later, res_mins_later, group, escalated, override_prio)
        (1001, customers[0], netops, "Phone", "Sector 14",
         "Internet completely down in entire area",
         "Internet is not working in our entire area of Sector 14. Several neighbours are facing the same issue since morning.",
         "In Progress", 3.1, 10, None, outage_group, True, "Critical"),
        (1002, customers[1], netops, "WhatsApp", "Sector 14",
         "No fiber connection — red LOS light on router",
         "My internet has been completely down since morning. Red LOS light blinking on the router. Neighbours also have no internet.",
         "Open", 2.6, None, None, outage_group, True, "Critical"),
        (1003, customers[2], netops, "Email", "Sector 14",
         "Business fiber outage blocking office meetings",
         "Complete internet outage at our Sector 14 office. Whole area seems down, cannot attend client meetings or run POS.",
         "In Progress", 2.4, 8, None, outage_group, True, "Critical"),
        (1004, customers[3], tech, "WhatsApp", "Sector 14",
         "Sector 14 broadband dead since 9 AM",
         "Broadband stopped working completely in Sector 14 near Cedar Lane. Multiple houses in the building have no connection.",
         "Open", 1.5, None, None, outage_group, True, "Critical"),
        (1005, customers[4], tech, "Phone", "Green Valley",
         "Very slow internet speed and buffering",
         "The internet speed is very slow today (under 8 Mbps on a 200 Mbps plan). Websites are taking too long to load.",
         "Open", 5.5, None, None, None, False, "Medium"),
        (1006, customers[5], tech, "Web", "Green Valley",
         "Frequent Wi-Fi disconnections during WFH",
         "My connection drops every 20 minutes during office meetings. Very frustrated as this has been happening since yesterday.",
         "In Progress", 10.0, 28, None, None, True, "High"),
        (1007, customers[6], billing, "Email", "North Park",
         "Double charged on monthly fiber invoice",
         "I was billed twice for my Business 500 plan this month (Rs. 2499 debited twice). Please process an urgent refund.",
         "Open", 6.2, None, None, None, False, "High"),
        (1008, customers[7], field, "Walk-in", "Central Zone",
         "Relocation request for new shop address",
         "We are shifting our shop two blocks down next week and need cable installation and router setup scheduled.",
         "In Progress", 18.0, 90, None, None, False, "Medium"),
        (1009, customers[8], tech, "WhatsApp", "Lake View",
         "High packet loss on gaming & video calls",
         "Getting intermittent packet loss and latency spikes above 180ms in the evenings.",
         "Resolved", 32.0, 42, 310, None, False, "Medium"),
        (1010, customers[9], billing, "Email", "South City",
         "Requesting GST invoice copy for March",
         "Thank you for the quick support earlier! Could you please send the GST invoice PDF for my March payment?",
         "Resolved", 48.0, 65, 195, None, False, "Low"),
        (1011, customers[4], billing, "Phone", "Green Valley",
         "Auto-pay deduction failed despite bank debit",
         "Amount was debited from my UPI account but the portal still shows bill unpaid. Please verify and activate my account.",
         "Resolved", 74.0, 25, 220, None, False, "High"),
        (1012, customers[6], netops, "Phone", "North Park",
         "Backup line router stopped powering on",
         "The primary modem in our North Park office has stopped responding since last night. Cannot reach cloud servers.",
         "Resolved", 96.0, 14, 150, None, False, "Critical"),
        (1013, customers[8], field, "Web", "Lake View",
         "New fiber connection activation follow-up",
         "Technician visited yesterday for fiber cable laying. Waiting for final activation of my new connection.",
         "Resolved", 120.0, 110, 860, None, False, "Medium"),
        (1014, customers[9], tech, "WhatsApp", "South City",
         "Portal login password reset not working",
         "Cannot log into the customer portal to change plan. Password reset email is not arriving.",
         "Resolved", 142.0, 50, 410, None, False, "Low"),
    ]

    for (
        num, customer, assignee, channel, area, subject, desc, status,
        hours_ago, fr_after, res_after, group, escalated, override_prio
    ) in raw_tickets:
        created_at = now - timedelta(hours=hours_ago)
        first_responded_at = (created_at + timedelta(minutes=fr_after)) if fr_after is not None else None
        resolved_at = (created_at + timedelta(minutes=res_after)) if res_after is not None else None
        updated_at = resolved_at or first_responded_at or created_at

        analysis = analyze_with_rules(subject, desc, area=area, channel=channel)
        priority = override_prio or analysis.priority
        ticket = Ticket(
            ticket_code=f"CD-{num}",
            customer_id=customer.id,
            created_by_id=manager.id if num % 2 == 0 else admin.id,
            assigned_to_id=assignee.id,
            issue_group_id=group.id if group else None,
            channel=channel,
            area=area,
            subject=subject,
            description=desc,
            category="Service Outage" if group else analysis.category,
            priority=priority,
            sentiment=analysis.sentiment,
            status=status,
            summary=analysis.summary,
            extracted_entities_json=json.dumps(analysis.extracted_entities),
            suggested_response=analysis.suggested_response,
            analysis_source="rule_based_fallback",
            analysis_confidence=analysis.confidence,
            fallback_reason="Seeded demo record (connect GROQ_API_KEY for live Groq triage)",
            is_outage_suspected=bool(group),
            is_escalated=escalated,
            similarity_score=0.84 if group and num > 1001 else (0.78 if num == 1005 else None),
            duplicate_of_ticket_id=None,
            resolution_notes="Resolved and line diagnostics verified stable." if status == "Resolved" else None,
            created_at=created_at,
            updated_at=updated_at,
            first_responded_at=first_responded_at,
            resolved_at=resolved_at,
        )
        db.add(ticket)
        db.flush()

        # SLA Record
        policy_name, fr_min, res_min = SLA_POLICIES.get(priority, SLA_POLICIES["Medium"])
        res_due = created_at + timedelta(minutes=res_min)
        fr_due = created_at + timedelta(minutes=fr_min)
        fr_breached = bool((first_responded_at and first_responded_at > fr_due) or (not first_responded_at and now > fr_due))
        res_breached = bool((resolved_at and resolved_at > res_due) or (not resolved_at and now > res_due))

        if status == "Resolved":
            sla_status = "Breached" if res_breached else "Met"
        elif res_breached:
            sla_status = "Breached"
        elif fr_breached:
            sla_status = "At Risk"
        else:
            sla_status = "On Track"

        db.add(
            SLARecord(
                ticket_id=ticket.id,
                policy_name=policy_name,
                first_response_minutes=fr_min,
                resolution_minutes=res_min,
                first_response_due_at=fr_due,
                resolution_due_at=res_due,
                first_responded_at=first_responded_at,
                resolved_at=resolved_at,
                first_response_breached=fr_breached,
                resolution_breached=res_breached,
                status=sla_status,
                updated_at=updated_at,
            )
        )

        # Activity timeline
        db.add(
            TicketActivity(
                ticket_id=ticket.id,
                actor_user_id=admin.id,
                actor_name=admin.full_name,
                action_type="created",
                description=f"Ticket {ticket.ticket_code} registered via {channel} for {customer.full_name} ({area}).",
                created_at=created_at,
            )
        )
        db.add(
            TicketActivity(
                ticket_id=ticket.id,
                actor_name="Rule-Based Fallback",
                action_type="ai_analysis",
                description=f"Classified as {ticket.category} | Priority: {priority} | Sentiment: {analysis.sentiment}.",
                created_at=created_at + timedelta(seconds=2),
            )
        )
        if group:
            db.add(
                TicketActivity(
                    ticket_id=ticket.id,
                    actor_name="Issue Detection",
                    action_type="grouped",
                    description=f"Linked to {group.group_code}: {group.title}. Possible area-wide outage flagged.",
                    created_at=created_at + timedelta(seconds=5),
                )
            )
        if first_responded_at:
            db.add(
                TicketActivity(
                    ticket_id=ticket.id,
                    actor_user_id=assignee.id,
                    actor_name=assignee.full_name,
                    action_type="comment",
                    description="Acknowledged complaint and started diagnostic checks.",
                    created_at=first_responded_at,
                )
            )
        if resolved_at:
            db.add(
                TicketActivity(
                    ticket_id=ticket.id,
                    actor_user_id=assignee.id,
                    actor_name=assignee.full_name,
                    action_type="updated",
                    description="Updated status: In Progress → Resolved. Customer notified.",
                    created_at=resolved_at,
                )
            )

    # 5. Operational Notifications
    sample_ticket = db.query(Ticket).filter(Ticket.ticket_code == "CD-1001").first()
    overdue_ticket = db.query(Ticket).filter(Ticket.ticket_code == "CD-1006").first()
    db.add_all(
        [
            Notification(
                recipient_role="manager",
                issue_group_id=outage_group.id,
                ticket_id=sample_ticket.id if sample_ticket else None,
                level="critical",
                title="Confirmed Outage: INC-101 (Sector 14)",
                message="4 related fiber complaints detected in Sector 14 within 3 hours. Field crew dispatch recommended.",
                is_read=False,
                created_at=now - timedelta(minutes=25),
            ),
            Notification(
                recipient_role="manager",
                ticket_id=overdue_ticket.id if overdue_ticket else None,
                level="warning",
                title="SLA Breached: CD-1006",
                message="High-priority Wi-Fi disconnection ticket in Green Valley has exceeded its 8h resolution target.",
                is_read=False,
                created_at=now - timedelta(minutes=45),
            ),
            Notification(
                recipient_user_id=netops.id,
                ticket_id=sample_ticket.id if sample_ticket else None,
                level="critical",
                title="Assigned: CD-1001",
                message="Critical Service Outage ticket escalated to Network Operations.",
                is_read=False,
                created_at=now - timedelta(hours=3),
            ),
            Notification(
                recipient_role="manager",
                level="success",
                title="Weekly SLA Snapshot Ready",
                message="6 tickets resolved with strong first-response turnaround across Technical & Billing teams.",
                is_read=True,
                created_at=now - timedelta(hours=12),
            ),
        ]
    )
    db.commit()
