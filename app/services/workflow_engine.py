from __future__ import annotations

import json
from datetime import timedelta

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import IssueGroup, Notification, SLARecord, Ticket, TicketActivity, User, ensure_utc, utcnow

# SLA Policy definitions (first response minutes, resolution minutes)
SLA_POLICIES: dict[str, tuple[str, int, int]] = {
    "Critical": ("P1 Critical Outage", 15, 120),     # 15m response / 2h resolution
    "High": ("P2 High Urgency", 60, 480),             # 1h response / 8h resolution
    "Medium": ("P3 Standard Support", 240, 1440),     # 4h response / 24h resolution
    "Low": ("P4 General Inquiry", 480, 4320),         # 8h response / 72h resolution
}

CATEGORY_DEPARTMENT_MAP: dict[str, list[str]] = {
    "Service Outage": ["Network Operations", "Technical Support"],
    "Technical": ["Technical Support", "Network Operations"],
    "Billing": ["Billing & Accounts", "General Support"],
    "Installation": ["Field Operations", "Technical Support"],
    "Account": ["Billing & Accounts", "General Support"],
    "General": ["General Support", "Technical Support"],
}


def auto_assign_staff(db: Session, category: str) -> User | None:
    """Assign ticket to the least-loaded active staff member matching the category department."""
    preferred_departments = CATEGORY_DEPARTMENT_MAP.get(category, ["General Support"])

    candidates: list[User] = []
    for dept in preferred_departments:
        users = (
            db.query(User)
            .filter(User.is_active.is_(True), User.department == dept)
            .all()
        )
        if users:
            candidates = users
            break

    if not candidates:
        candidates = (
            db.query(User)
            .filter(User.is_active.is_(True), User.role.in_(["staff", "manager"]))
            .all()
        )
    if not candidates:
        candidates = db.query(User).filter(User.is_active.is_(True)).all()
    if not candidates:
        return None

    # Pick agent with fewest open/in-progress tickets
    best_user = candidates[0]
    best_load = 10**9
    for user in candidates:
        load = (
            db.query(func.count(Ticket.id))
            .filter(Ticket.assigned_to_id == user.id, Ticket.status != "Resolved")
            .scalar()
            or 0
        )
        if load < best_load:
            best_load = load
            best_user = user
    return best_user


def create_sla_record(db: Session, ticket: Ticket) -> SLARecord:
    """Create SLA deadlines based on ticket priority."""
    policy_name, fr_min, res_min = SLA_POLICIES.get(ticket.priority, SLA_POLICIES["Medium"])
    created = ensure_utc(ticket.created_at) or utcnow()
    sla = SLARecord(
        ticket_id=ticket.id,
        policy_name=policy_name,
        first_response_minutes=fr_min,
        resolution_minutes=res_min,
        first_response_due_at=created + timedelta(minutes=fr_min),
        resolution_due_at=created + timedelta(minutes=res_min),
        status="On Track",
    )
    db.add(sla)
    db.flush()
    return sla


def evaluate_sla_status(sla: SLARecord, ticket_status: str) -> tuple[str, bool, int]:
    """Compute live SLA status, overdue flag, and minutes remaining until resolution deadline."""
    now = utcnow()
    res_due = ensure_utc(sla.resolution_due_at) or now
    fr_due = ensure_utc(sla.first_response_due_at) or now

    if ticket_status == "Resolved" and sla.resolved_at:
        resolved_at = ensure_utc(sla.resolved_at) or now
        breached = resolved_at > res_due
        return ("Breached" if breached else "Met"), breached, 0

    minutes_remaining = int((res_due - now).total_seconds() // 60)
    fr_breached = (sla.first_responded_at is None and now > fr_due) or sla.first_response_breached
    res_breached = now > res_due or sla.resolution_breached

    if res_breached:
        return "Breached", True, minutes_remaining
    if fr_breached or minutes_remaining <= max(30, int(sla.resolution_minutes * 0.2)):
        return "At Risk", False, minutes_remaining
    return "On Track", False, minutes_remaining


def log_activity(
    db: Session,
    ticket_id: int,
    action_type: str,
    description: str,
    actor_user: User | None = None,
    actor_name: str | None = None,
    metadata: dict | None = None,
) -> TicketActivity:
    """Append an entry to the ticket audit timeline."""
    activity = TicketActivity(
        ticket_id=ticket_id,
        actor_user_id=actor_user.id if actor_user else None,
        actor_name=actor_name or (actor_user.full_name if actor_user else "ClientDesk Engine"),
        action_type=action_type,
        description=description,
        metadata_json=json.dumps(metadata) if metadata else None,
    )
    db.add(activity)
    db.flush()
    return activity


def create_notification(
    db: Session,
    title: str,
    message: str,
    level: str = "info",
    ticket_id: int | None = None,
    issue_group_id: int | None = None,
    recipient_user_id: int | None = None,
    recipient_role: str | None = None,
) -> Notification:
    """Create an operational notification for staff or managers."""
    notif = Notification(
        title=title,
        message=message,
        level=level,
        ticket_id=ticket_id,
        issue_group_id=issue_group_id,
        recipient_user_id=recipient_user_id,
        recipient_role=recipient_role,
    )
    db.add(notif)
    db.flush()
    return notif


def run_sla_sweep(db: Session) -> dict[str, int]:
    """Scan open tickets, refresh SLA status, escalate overdue tickets, and notify managers."""
    now = utcnow()
    active_tickets = db.query(Ticket).filter(Ticket.status != "Resolved").all()

    checked = 0
    newly_breached = 0
    newly_escalated = 0

    for ticket in active_tickets:
        sla = ticket.sla_record
        if not sla:
            continue
        checked += 1
        old_status = sla.status
        fr_due = ensure_utc(sla.first_response_due_at) or now
        res_due = ensure_utc(sla.resolution_due_at) or now

        if sla.first_responded_at is None and now > fr_due:
            sla.first_response_breached = True
        if now > res_due:
            sla.resolution_breached = True

        new_status, _is_overdue, _mins = evaluate_sla_status(sla, ticket.status)
        sla.status = new_status
        sla.updated_at = now

        if new_status == "Breached" and old_status != "Breached":
            newly_breached += 1
            create_notification(
                db,
                title=f"SLA Breached: {ticket.ticket_code}",
                message=f"Resolution deadline exceeded for {ticket.priority} ticket in {ticket.area}: {ticket.subject}.",
                level="critical",
                ticket_id=ticket.id,
                recipient_role="manager",
            )
            log_activity(
                db,
                ticket_id=ticket.id,
                action_type="sla_breach",
                description="SLA resolution deadline breached; managers notified.",
                actor_name="Workflow Engine",
            )

            if not ticket.is_escalated:
                ticket.is_escalated = True
                newly_escalated += 1
                log_activity(
                    db,
                    ticket_id=ticket.id,
                    action_type="escalated",
                    description="Ticket automatically escalated due to SLA breach.",
                    actor_name="Workflow Engine",
                )

    db.commit()
    return {
        "checked_tickets": checked,
        "newly_breached": newly_breached,
        "newly_escalated": newly_escalated,
    }


def notify_ticket_created(
    db: Session,
    ticket: Ticket,
    assigned_user: User | None,
    issue_group: IssueGroup | None,
    outage_detected: bool,
) -> None:
    """Emit notifications for newly created tickets, critical escalations, and outages."""
    if assigned_user:
        create_notification(
            db,
            title=f"Assigned: {ticket.ticket_code}",
            message=f"{ticket.priority} {ticket.category} complaint from {ticket.area}: {ticket.subject}",
            level="warning" if ticket.priority == "High" else ("critical" if ticket.priority == "Critical" else "info"),
            ticket_id=ticket.id,
            recipient_user_id=assigned_user.id,
        )

    if ticket.priority == "Critical" or ticket.is_escalated:
        create_notification(
            db,
            title=f"Critical Ticket Escalated: {ticket.ticket_code}",
            message=f"Urgent {ticket.category} issue in {ticket.area} requires immediate attention.",
            level="critical",
            ticket_id=ticket.id,
            recipient_role="manager",
        )

    if outage_detected and issue_group:
        create_notification(
            db,
            title=f"Possible Outage Detected: {issue_group.group_code}",
            message=f"Multiple related complaints detected in {ticket.area}. Grouped under {issue_group.group_code} for investigation.",
            level="critical",
            ticket_id=ticket.id,
            issue_group_id=issue_group.id,
            recipient_role="manager",
        )
