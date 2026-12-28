from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import IssueGroup, Ticket, User, ensure_utc, utcnow
from app.schemas import IssueGroupOut, IssueGroupUpdate
from app.security import get_current_user, require_roles
from app.services.workflow_engine import create_notification, evaluate_sla_status, log_activity

router = APIRouter(prefix="/api/issues", tags=["Issue Groups & Outages"])


def _serialize_group(g: IssueGroup) -> IssueGroupOut:
    tickets = sorted(g.tickets, key=lambda t: ensure_utc(t.created_at) or utcnow(), reverse=True)
    return IssueGroupOut(
        id=g.id,
        group_code=g.group_code,
        title=g.title,
        category=g.category,
        area=g.area,
        severity=g.severity,
        status=g.status,
        suspected_outage=g.suspected_outage,
        summary=g.summary,
        ticket_count=len(tickets),
        open_ticket_count=sum(1 for t in tickets if t.status != "Resolved"),
        created_at=ensure_utc(g.created_at) or utcnow(),
        updated_at=ensure_utc(g.updated_at) or utcnow(),
        resolved_at=ensure_utc(g.resolved_at),
        tickets=[
            {
                "id": t.id,
                "ticket_code": t.ticket_code,
                "subject": t.subject,
                "status": t.status,
                "priority": t.priority,
                "area": t.area,
                "customer_name": t.customer.full_name if t.customer else "Customer",
                "similarity_score": t.similarity_score,
                "created_at": (ensure_utc(t.created_at) or utcnow()).isoformat(),
            }
            for t in tickets
        ],
    )


@router.get("", response_model=list[IssueGroupOut])
def list_issue_groups(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[IssueGroupOut]:
    groups = (
        db.query(IssueGroup)
        .options(joinedload(IssueGroup.tickets).joinedload(Ticket.customer))
        .order_by(IssueGroup.updated_at.desc())
        .all()
    )
    return [_serialize_group(g) for g in groups]


@router.patch("/{group_id}", response_model=IssueGroupOut)
def update_issue_group(
    group_id: int,
    payload: IssueGroupUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
) -> IssueGroupOut:
    group = db.get(IssueGroup, group_id)
    if not group:
        raise HTTPException(status_code=404, detail="Issue group not found")

    now = utcnow()
    if payload.title is not None:
        group.title = payload.title.strip()
    if payload.severity is not None:
        group.severity = payload.severity
    if payload.suspected_outage is not None:
        group.suspected_outage = payload.suspected_outage
    if payload.summary is not None:
        group.summary = payload.summary.strip()
    if payload.status is not None:
        group.status = payload.status
        if payload.status == "Resolved":
            group.resolved_at = now
        elif payload.status == "Confirmed Outage":
            group.suspected_outage = True
            create_notification(
                db,
                title=f"Confirmed Outage: {group.group_code}",
                message=f"{current_user.full_name} confirmed an active outage in {group.area or 'multiple areas'}.",
                level="critical",
                issue_group_id=group.id,
                recipient_role="staff",
            )

    if payload.resolve_linked_tickets:
        group.status = "Resolved"
        group.resolved_at = now
        for ticket in group.tickets:
            if ticket.status != "Resolved":
                ticket.status = "Resolved"
                ticket.resolved_at = now
                if not ticket.first_responded_at:
                    ticket.first_responded_at = now
                ticket.resolution_notes = (
                    ticket.resolution_notes
                    or f"Resolved together with incident group {group.group_code}."
                )
                if ticket.sla_record:
                    ticket.sla_record.resolved_at = now
                    if not ticket.sla_record.first_responded_at:
                        ticket.sla_record.first_responded_at = now
                    live_status, _, _ = evaluate_sla_status(ticket.sla_record, "Resolved")
                    ticket.sla_record.status = live_status
                log_activity(
                    db,
                    ticket_id=ticket.id,
                    actor_user=current_user,
                    action_type="bulk_resolved",
                    description=f"Resolved via issue group {group.group_code} resolution.",
                )

    group.updated_at = now
    db.commit()
    db.refresh(group)
    return _serialize_group(group)


@router.post("/{group_id}/unlink/{ticket_id}", response_model=IssueGroupOut)
def unlink_ticket(
    group_id: int,
    ticket_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin", "manager")),
) -> IssueGroupOut:
    group = db.get(IssueGroup, group_id)
    ticket = db.get(Ticket, ticket_id)
    if not group or not ticket or ticket.issue_group_id != group.id:
        raise HTTPException(status_code=404, detail="Ticket not linked to this issue group")

    ticket.issue_group_id = None
    log_activity(
        db,
        ticket_id=ticket.id,
        actor_user=current_user,
        action_type="unlinked",
        description=f"Removed from issue group {group.group_code}.",
    )
    db.commit()
    db.refresh(group)
    return _serialize_group(group)
