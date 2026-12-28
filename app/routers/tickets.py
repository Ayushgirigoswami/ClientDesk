from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.database import get_db
from app.models import Ticket, TicketActivity, User, ensure_utc, utcnow
from app.schemas import (
    AIAnalysisResult,
    AIAnalyzeRequest,
    ActivityOut,
    CustomerOut,
    SLARecordOut,
    TicketCommentCreate,
    TicketCreate,
    TicketDetailOut,
    TicketSummaryOut,
    TicketUpdate,
    UserOut,
)
from app.security import get_current_user, require_roles
from app.services.ai_engine import analyze_complaint
from app.services.issue_detection import compute_embedding, find_similar_tickets
from app.services.ticket_service import create_ticket_pipeline
from app.services.workflow_engine import (
    create_notification,
    evaluate_sla_status,
    log_activity,
)

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])


def _serialize_activity(a: TicketActivity, ticket_code: str | None = None) -> ActivityOut:
    meta = None
    if a.metadata_json:
        try:
            meta = json.loads(a.metadata_json)
        except json.JSONDecodeError:
            meta = None
    return ActivityOut(
        id=a.id,
        ticket_id=a.ticket_id,
        ticket_code=ticket_code,
        actor_user_id=a.actor_user_id,
        actor_name=a.actor_name,
        action_type=a.action_type,
        description=a.description,
        metadata=meta,
        created_at=ensure_utc(a.created_at) or utcnow(),
    )


def _serialize_sla(ticket: Ticket) -> tuple[SLARecordOut | None, str | None, bool]:
    sla = ticket.sla_record
    if not sla:
        return None, None, False
    live_status, is_overdue, mins_remaining = evaluate_sla_status(sla, ticket.status)
    out = SLARecordOut(
        id=sla.id,
        ticket_id=sla.ticket_id,
        policy_name=sla.policy_name,
        first_response_minutes=sla.first_response_minutes,
        resolution_minutes=sla.resolution_minutes,
        first_response_due_at=ensure_utc(sla.first_response_due_at) or utcnow(),
        resolution_due_at=ensure_utc(sla.resolution_due_at) or utcnow(),
        first_responded_at=ensure_utc(sla.first_responded_at),
        resolved_at=ensure_utc(sla.resolved_at),
        first_response_breached=sla.first_response_breached,
        resolution_breached=sla.resolution_breached,
        status=live_status,
        is_overdue=is_overdue,
        minutes_remaining=mins_remaining,
    )
    return out, live_status, is_overdue


def serialize_ticket_summary(t: Ticket) -> TicketSummaryOut:
    sla_out, live_sla_status, is_overdue = _serialize_sla(t)
    return TicketSummaryOut(
        id=t.id,
        ticket_code=t.ticket_code,
        subject=t.subject,
        channel=t.channel,
        area=t.area,
        category=t.category,
        priority=t.priority,
        sentiment=t.sentiment,
        status=t.status,
        analysis_source=t.analysis_source,
        is_outage_suspected=t.is_outage_suspected,
        is_escalated=t.is_escalated,
        duplicate_of_ticket_id=t.duplicate_of_ticket_id,
        similarity_score=t.similarity_score,
        issue_group_id=t.issue_group_id,
        issue_group_code=t.issue_group.group_code if t.issue_group else None,
        customer_id=t.customer_id,
        customer_name=t.customer.full_name if t.customer else "Unknown",
        customer_phone=t.customer.phone if t.customer else "",
        assigned_to_id=t.assigned_to_id,
        assigned_to_name=t.assigned_to.full_name if t.assigned_to else None,
        sla_status=live_sla_status,
        resolution_due_at=sla_out.resolution_due_at if sla_out else None,
        is_overdue=is_overdue and t.status != "Resolved",
        created_at=ensure_utc(t.created_at) or utcnow(),
        updated_at=ensure_utc(t.updated_at) or utcnow(),
        resolved_at=ensure_utc(t.resolved_at),
    )


def serialize_ticket_detail(db: Session, t: Ticket) -> TicketDetailOut:
    summary = serialize_ticket_summary(t)
    sla_out, _, _ = _serialize_sla(t)
    entities = {}
    if t.extracted_entities_json:
        try:
            entities = json.loads(t.extracted_entities_json)
        except json.JSONDecodeError:
            entities = {}

    related, _ = find_similar_tickets(
        db,
        subject=t.subject,
        description=t.description,
        area=t.area,
        exclude_ticket_id=t.id,
        limit=5,
    )

    cust = t.customer
    cust_out = CustomerOut(
        id=cust.id,
        full_name=cust.full_name,
        email=cust.email,
        phone=cust.phone,
        account_number=cust.account_number,
        area=cust.area,
        address=cust.address,
        plan_name=cust.plan_name,
        created_at=ensure_utc(cust.created_at) or utcnow(),
        ticket_count=len(cust.tickets),
        open_ticket_count=sum(1 for tk in cust.tickets if tk.status != "Resolved"),
    )

    return TicketDetailOut(
        **summary.model_dump(),
        description=t.description,
        summary=t.summary,
        extracted_entities=entities,
        suggested_response=t.suggested_response,
        analysis_confidence=t.analysis_confidence,
        fallback_reason=t.fallback_reason,
        resolution_notes=t.resolution_notes,
        first_responded_at=ensure_utc(t.first_responded_at),
        customer=cust_out,
        assigned_to=UserOut.model_validate(t.assigned_to) if t.assigned_to else None,
        sla_record=sla_out,
        activities=[_serialize_activity(a, t.ticket_code) for a in t.activities],
        related_tickets=related,
    )


@router.post("/analyze-preview", response_model=AIAnalysisResult)
def analyze_preview(
    payload: AIAnalyzeRequest,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> AIAnalysisResult:
    """Preview AI classification, sentiment, priority, entities, and similar tickets before saving."""
    result = analyze_complaint(
        payload.subject,
        payload.description,
        area=payload.area,
        channel=payload.channel,
    )
    embedding, embed_engine = compute_embedding(f"{payload.subject} {payload.description}")
    similar, sim_engine = find_similar_tickets(
        db,
        subject=payload.subject,
        description=payload.description,
        area=payload.area,
        embedding=embedding,
        limit=5,
    )
    return AIAnalysisResult(
        category=result.category,
        priority=result.priority,  # type: ignore[arg-type]
        sentiment=result.sentiment,  # type: ignore[arg-type]
        summary=result.summary,
        is_outage_suspected=result.is_outage_suspected,
        extracted_entities=result.extracted_entities,
        suggested_response=result.suggested_response,
        analysis_source=result.analysis_source,  # type: ignore[arg-type]
        confidence=result.confidence,
        fallback_reason=result.fallback_reason,
        similar_tickets=similar,
        embedding_engine=embed_engine if embed_engine != "tfidf-cosine" else sim_engine,
    )


@router.get("", response_model=list[TicketSummaryOut])
def list_tickets(
    search: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    priority: str | None = Query(default=None),
    category: str | None = Query(default=None),
    area: str | None = Query(default=None),
    assigned_to_id: int | None = Query(default=None),
    overdue_only: bool = Query(default=False),
    outage_only: bool = Query(default=False),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> list[TicketSummaryOut]:
    query = db.query(Ticket).options(
        joinedload(Ticket.customer),
        joinedload(Ticket.assigned_to),
        joinedload(Ticket.issue_group),
        joinedload(Ticket.sla_record),
    )

    if status_filter and status_filter != "All":
        query = query.filter(Ticket.status == status_filter)
    if priority and priority != "All":
        query = query.filter(Ticket.priority == priority)
    if category and category != "All":
        query = query.filter(Ticket.category == category)
    if area and area != "All":
        query = query.filter(Ticket.area.ilike(f"%{area.strip()}%"))
    if assigned_to_id is not None:
        query = query.filter(Ticket.assigned_to_id == assigned_to_id)
    if outage_only:
        query = query.filter(Ticket.is_outage_suspected.is_(True))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Ticket.ticket_code.ilike(term),
                Ticket.subject.ilike(term),
                Ticket.description.ilike(term),
                Ticket.area.ilike(term),
            )
        )

    tickets = query.order_by(Ticket.created_at.desc()).limit(limit).all()
    summaries = [serialize_ticket_summary(t) for t in tickets]
    if overdue_only:
        summaries = [s for s in summaries if s.is_overdue]
    return summaries


@router.post("", response_model=TicketDetailOut, status_code=status.HTTP_201_CREATED)
def create_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetailOut:
    ticket, _similar = create_ticket_pipeline(db, payload, current_user)
    return serialize_ticket_detail(db, ticket)


@router.get("/{ticket_id}", response_model=TicketDetailOut)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> TicketDetailOut:
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.assigned_to),
            joinedload(Ticket.issue_group),
            joinedload(Ticket.sla_record),
            joinedload(Ticket.activities),
        )
        .filter(Ticket.id == ticket_id)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return serialize_ticket_detail(db, ticket)


@router.patch("/{ticket_id}", response_model=TicketDetailOut)
def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetailOut:
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    now = utcnow()
    changes: list[str] = []

    if payload.status and payload.status != ticket.status:
        old_status = ticket.status
        ticket.status = payload.status
        changes.append(f"status: {old_status} → {payload.status}")

        if payload.status == "In Progress" and not ticket.first_responded_at:
            ticket.first_responded_at = now
            if ticket.sla_record and not ticket.sla_record.first_responded_at:
                ticket.sla_record.first_responded_at = now

        if payload.status == "Resolved":
            ticket.resolved_at = now
            if not ticket.first_responded_at:
                ticket.first_responded_at = now
            if ticket.sla_record:
                ticket.sla_record.resolved_at = now
                if not ticket.sla_record.first_responded_at:
                    ticket.sla_record.first_responded_at = now
                live_status, _ov, _mins = evaluate_sla_status(ticket.sla_record, "Resolved")
                ticket.sla_record.status = live_status
            create_notification(
                db,
                title=f"Resolved: {ticket.ticket_code}",
                message=f"Ticket resolved by {current_user.full_name}.",
                level="success",
                ticket_id=ticket.id,
                recipient_role="manager",
            )
        elif old_status == "Resolved" and payload.status != "Resolved":
            ticket.resolved_at = None
            if ticket.sla_record:
                ticket.sla_record.resolved_at = None

    if payload.priority and payload.priority != ticket.priority:
        old_p = ticket.priority
        ticket.priority = payload.priority
        changes.append(f"priority: {old_p} → {payload.priority}")
        if payload.priority == "Critical" and not ticket.is_escalated:
            ticket.is_escalated = True
            changes.append("auto-escalated")

    if payload.category and payload.category != ticket.category:
        old_c = ticket.category
        ticket.category = payload.category
        changes.append(f"category: {old_c} → {payload.category}")

    if payload.area and payload.area != ticket.area:
        ticket.area = payload.area.strip()
        changes.append(f"area updated to {ticket.area}")

    if payload.assigned_to_id is not None and payload.assigned_to_id != ticket.assigned_to_id:
        assignee = db.get(User, payload.assigned_to_id)
        if not assignee:
            raise HTTPException(status_code=404, detail="Assigned staff member not found")
        ticket.assigned_to_id = assignee.id
        changes.append(f"assigned to {assignee.full_name}")
        create_notification(
            db,
            title=f"Assigned: {ticket.ticket_code}",
            message=f"{current_user.full_name} assigned this {ticket.priority} ticket to you.",
            level="info",
            ticket_id=ticket.id,
            recipient_user_id=assignee.id,
        )

    if payload.is_escalated is not None and payload.is_escalated != ticket.is_escalated:
        ticket.is_escalated = payload.is_escalated
        changes.append("escalated to management" if payload.is_escalated else "escalation cleared")
        if payload.is_escalated:
            create_notification(
                db,
                title=f"Escalated: {ticket.ticket_code}",
                message=f"Manually escalated by {current_user.full_name} ({ticket.area}).",
                level="critical",
                ticket_id=ticket.id,
                recipient_role="manager",
            )

    if payload.resolution_notes is not None:
        ticket.resolution_notes = payload.resolution_notes.strip()
        changes.append("updated resolution notes")

    if payload.first_response_sent and not ticket.first_responded_at:
        ticket.first_responded_at = now
        if ticket.sla_record:
            ticket.sla_record.first_responded_at = now
        changes.append("first response recorded")

    if changes:
        ticket.updated_at = now
        log_activity(
            db,
            ticket_id=ticket.id,
            actor_user=current_user,
            action_type="updated",
            description=f"Updated {', '.join(changes)}.",
        )
        db.commit()
        db.refresh(ticket)

    return serialize_ticket_detail(db, ticket)


@router.post("/{ticket_id}/comments", response_model=TicketDetailOut)
def add_comment(
    ticket_id: int,
    payload: TicketCommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> TicketDetailOut:
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    now = utcnow()
    if payload.mark_first_response and not ticket.first_responded_at:
        ticket.first_responded_at = now
        if ticket.sla_record and not ticket.sla_record.first_responded_at:
            ticket.sla_record.first_responded_at = now

    ticket.updated_at = now
    log_activity(
        db,
        ticket_id=ticket.id,
        actor_user=current_user,
        action_type="comment",
        description=payload.message.strip(),
    )
    db.commit()
    db.refresh(ticket)
    return serialize_ticket_detail(db, ticket)


@router.delete("/{ticket_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_roles("admin", "manager")),
) -> None:
    ticket = db.get(Ticket, ticket_id)
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    db.delete(ticket)
    db.commit()
