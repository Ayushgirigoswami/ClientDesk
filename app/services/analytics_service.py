from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta

from sqlalchemy.orm import Session

from app.models import IssueGroup, Ticket, ensure_utc, utcnow
from app.services.workflow_engine import evaluate_sla_status


def build_dashboard_metrics(db: Session) -> dict:
    """Aggregate real-time KPIs, SLA metrics, distributions, trends, and recurring issue insights."""
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).all()
    groups = db.query(IssueGroup).order_by(IssueGroup.updated_at.desc()).all()
    now = utcnow()

    total = len(tickets)
    open_count = sum(1 for t in tickets if t.status == "Open")
    in_progress_count = sum(1 for t in tickets if t.status == "In Progress")
    resolved_count = sum(1 for t in tickets if t.status == "Resolved")

    critical_open = sum(1 for t in tickets if t.priority == "Critical" and t.status != "Resolved")
    high_open = sum(1 for t in tickets if t.priority == "High" and t.status != "Resolved")
    escalated_open = sum(1 for t in tickets if t.is_escalated and t.status != "Resolved")

    category_counts: Counter[str] = Counter()
    priority_counts: Counter[str] = Counter()
    sentiment_counts: Counter[str] = Counter()
    channel_counts: Counter[str] = Counter()
    area_counts: Counter[str] = Counter()
    analysis_source_counts: Counter[str] = Counter()

    resolution_minutes_list: list[float] = []
    first_response_minutes_list: list[float] = []
    sla_tracked = 0
    sla_compliant = 0
    overdue_count = 0
    at_risk_count = 0
    duplicate_flagged = 0

    for t in tickets:
        category_counts[t.category] += 1
        priority_counts[t.priority] += 1
        sentiment_counts[t.sentiment] += 1
        channel_counts[t.channel] += 1
        area_counts[t.area] += 1
        analysis_source_counts[t.analysis_source] += 1

        if t.duplicate_of_ticket_id or (t.similarity_score and t.similarity_score >= 0.72):
            duplicate_flagged += 1

        created = ensure_utc(t.created_at) or now
        if t.first_responded_at:
            fr = ensure_utc(t.first_responded_at) or now
            first_response_minutes_list.append(max(1.0, (fr - created).total_seconds() / 60.0))
        if t.status == "Resolved" and t.resolved_at:
            res = ensure_utc(t.resolved_at) or now
            resolution_minutes_list.append(max(1.0, (res - created).total_seconds() / 60.0))

        if t.sla_record:
            sla_tracked += 1
            status_str, is_overdue, _mins = evaluate_sla_status(t.sla_record, t.status)
            if status_str in ("Met", "On Track", "At Risk"):
                sla_compliant += 1
            if is_overdue and t.status != "Resolved":
                overdue_count += 1
            if status_str == "At Risk" and t.status != "Resolved":
                at_risk_count += 1

    avg_resolution_hours = (
        round((sum(resolution_minutes_list) / len(resolution_minutes_list)) / 60.0, 2)
        if resolution_minutes_list
        else 0.0
    )
    avg_first_response_minutes = (
        round(sum(first_response_minutes_list) / len(first_response_minutes_list), 1)
        if first_response_minutes_list
        else 0.0
    )
    sla_compliance_rate = (
        round((sla_compliant / sla_tracked) * 100.0, 1) if sla_tracked > 0 else 100.0
    )

    # 7-day daily trend (created vs resolved)
    daily_created: dict[str, int] = defaultdict(int)
    daily_resolved: dict[str, int] = defaultdict(int)
    for t in tickets:
        c_date = (ensure_utc(t.created_at) or now).strftime("%Y-%m-%d")
        daily_created[c_date] += 1
        if t.resolved_at:
            r_date = (ensure_utc(t.resolved_at) or now).strftime("%Y-%m-%d")
            daily_resolved[r_date] += 1

    trend_7d = []
    for offset in range(6, -1, -1):
        day = now - timedelta(days=offset)
        key = day.strftime("%Y-%m-%d")
        label = day.strftime("%b %d")
        trend_7d.append(
            {
                "date": key,
                "label": label,
                "created": daily_created.get(key, 0),
                "resolved": daily_resolved.get(key, 0),
            }
        )

    active_outages = [
        {
            "id": g.id,
            "group_code": g.group_code,
            "title": g.title,
            "area": g.area,
            "severity": g.severity,
            "status": g.status,
            "suspected_outage": g.suspected_outage,
            "ticket_count": len(g.tickets),
            "open_ticket_count": sum(1 for tk in g.tickets if tk.status != "Resolved"),
        }
        for g in groups
        if g.status in ("Investigating", "Confirmed Outage")
    ]

    top_areas = [
        {"area": area, "count": count}
        for area, count in area_counts.most_common(6)
    ]

    return {
        "kpis": {
            "total_tickets": total,
            "open_tickets": open_count,
            "in_progress_tickets": in_progress_count,
            "resolved_tickets": resolved_count,
            "critical_open": critical_open,
            "high_open": high_open,
            "escalated_open": escalated_open,
            "overdue_tickets": overdue_count,
            "at_risk_tickets": at_risk_count,
            "avg_resolution_hours": avg_resolution_hours,
            "avg_first_response_minutes": avg_first_response_minutes,
            "sla_compliance_rate": sla_compliance_rate,
            "active_outage_groups": len(active_outages),
            "duplicate_flagged": duplicate_flagged,
        },
        "distributions": {
            "by_category": [{"name": k, "count": v} for k, v in category_counts.most_common()],
            "by_priority": [
                {"name": p, "count": priority_counts.get(p, 0)}
                for p in ["Critical", "High", "Medium", "Low"]
            ],
            "by_sentiment": [
                {"name": s, "count": sentiment_counts.get(s, 0)}
                for s in ["Negative", "Neutral", "Positive"]
            ],
            "by_channel": [{"name": k, "count": v} for k, v in channel_counts.most_common()],
            "by_status": [
                {"name": "Open", "count": open_count},
                {"name": "In Progress", "count": in_progress_count},
                {"name": "Resolved", "count": resolved_count},
            ],
        },
        "trend_7d": trend_7d,
        "top_areas": top_areas,
        "active_outages": active_outages,
        "ai_metrics": {
            "groq_analyzed": analysis_source_counts.get("groq", 0),
            "rule_fallback_analyzed": analysis_source_counts.get("rule_based_fallback", 0),
            "duplicate_candidates_flagged": duplicate_flagged,
            "issue_groups_total": len(groups),
            "avg_confidence": round(
                sum(t.analysis_confidence for t in tickets) / total, 2
            ) if total else 0.0,
        },
    }
