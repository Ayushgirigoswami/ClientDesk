from __future__ import annotations

import json

from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models import Customer, Ticket, User
from app.schemas import TicketCreate
from app.services.ai_engine import analyze_complaint, analyze_with_rules
from app.services.issue_detection import (
    compute_embedding,
    evaluate_and_group_issue,
    find_similar_tickets,
)
from app.services.workflow_engine import (
    auto_assign_staff,
    create_sla_record,
    log_activity,
    notify_ticket_created,
)


def generate_ticket_code(db: Session) -> str:
    """Generate a unique human-readable ticket code (e.g., CD-1001)."""
    last = db.query(Ticket).order_by(Ticket.id.desc()).first()
    next_num = (last.id + 1001) if last else 1001
    while db.query(Ticket).filter(Ticket.ticket_code == f"CD-{next_num}").first():
        next_num += 1
    return f"CD-{next_num}"


def _resolve_or_create_customer(db: Session, payload: TicketCreate) -> Customer:
    if payload.customer_id:
        customer = db.get(Customer, payload.customer_id)
        if not customer:
            raise HTTPException(status_code=404, detail="Customer not found")
        return customer

    if not payload.customer_name or not payload.customer_phone:
        raise HTTPException(
            status_code=400,
            detail="Provide either customer_id or both customer_name and customer_phone",
        )

    existing = (
        db.query(Customer)
        .filter(Customer.phone == payload.customer_phone.strip())
        .first()
    )
    if existing:
        return existing

    if payload.customer_email:
        existing_email = (
            db.query(Customer)
            .filter(Customer.email == payload.customer_email.strip().lower())
            .first()
        )
        if existing_email:
            return existing_email

    last_cust = db.query(Customer).order_by(Customer.id.desc()).first()
    acc_num = f"ISP-{(last_cust.id + 1001) if last_cust else 1001}"

    customer = Customer(
        full_name=payload.customer_name.strip(),
        phone=payload.customer_phone.strip(),
        email=payload.customer_email.strip().lower() if payload.customer_email else None,
        area=payload.area.strip() or "Central Zone",
        account_number=acc_num,
    )
    db.add(customer)
    db.flush()
    return customer


def create_ticket_pipeline(
    db: Session,
    payload: TicketCreate,
    actor: User,
) -> tuple[Ticket, list[dict]]:
    """Full ClientDesk complaint ingestion pipeline:
    Validate -> Customer -> AI Analysis -> Embeddings & Similarity -> Create Ticket ->
    Group/Outage Check -> Auto-Assign -> SLA -> Escalation -> Notifications -> Audit Log
    """
    customer = _resolve_or_create_customer(db, payload)
    effective_area = (payload.area or customer.area or "Central Zone").strip()

    # 1. AI Analysis (Groq with rule-based fallback)
    if payload.use_ai:
        analysis = analyze_complaint(
            payload.subject,
            payload.description,
            area=effective_area,
            channel=payload.channel,
        )
    else:
        analysis = analyze_with_rules(
            payload.subject,
            payload.description,
            area=effective_area,
            channel=payload.channel,
            fallback_reason="AI skipped by operator",
        )

    category = payload.category_override or analysis.category
    priority = payload.priority_override or analysis.priority

    # 2. Compute embedding + find similar / duplicate complaints
    embedding, _embed_engine = compute_embedding(f"{payload.subject} {payload.description}")
    similar_tickets, _sim_engine = find_similar_tickets(
        db,
        subject=payload.subject,
        description=payload.description,
        area=effective_area,
        embedding=embedding,
        limit=5,
    )

    top_match = similar_tickets[0] if similar_tickets else None
    duplicate_of_id = (
        top_match["ticket_id"]
        if (top_match and top_match.get("is_duplicate_candidate"))
        else None
    )
    similarity_score = top_match["similarity_score"] if top_match else None

    # 3. Auto-assignment
    assigned_user: User | None = None
    if payload.assigned_to_id:
        assigned_user = db.get(User, payload.assigned_to_id)
    if not assigned_user:
        assigned_user = auto_assign_staff(db, category)

    # 4. Create ticket record
    ticket = Ticket(
        ticket_code=generate_ticket_code(db),
        customer_id=customer.id,
        created_by_id=actor.id,
        assigned_to_id=assigned_user.id if assigned_user else None,
        duplicate_of_ticket_id=duplicate_of_id,
        channel=payload.channel,
        area=effective_area,
        subject=payload.subject.strip(),
        description=payload.description.strip(),
        category=category,
        priority=priority,
        sentiment=analysis.sentiment,
        status="Open",
        summary=analysis.summary,
        extracted_entities_json=json.dumps(analysis.extracted_entities),
        suggested_response=analysis.suggested_response,
        analysis_source=analysis.analysis_source,
        analysis_confidence=analysis.confidence,
        fallback_reason=analysis.fallback_reason,
        ai_raw_json=analysis.raw_json,
        is_outage_suspected=analysis.is_outage_suspected,
        is_escalated=(priority == "Critical"),
        similarity_score=similarity_score,
        embedding_json=json.dumps(embedding) if embedding else None,
    )
    db.add(ticket)
    db.flush()

    # 5. Evaluate issue grouping & possible area-wide outage
    issue_group, outage_detected = evaluate_and_group_issue(db, ticket, similar_tickets)
    if (outage_detected or (issue_group and issue_group.suspected_outage)) and ticket.priority not in ("Critical",):
        ticket.priority = "Critical"
        ticket.is_escalated = True

    # 6. Create SLA tracking record
    create_sla_record(db, ticket)

    # 7. Audit trail logs
    log_activity(
        db,
        ticket_id=ticket.id,
        actor_user=actor,
        action_type="created",
        description=f"Ticket {ticket.ticket_code} created via {ticket.channel} for {customer.full_name} ({effective_area}).",
    )
    log_activity(
        db,
        ticket_id=ticket.id,
        actor_name="AI Engine" if analysis.analysis_source == "groq" else "Rule-Based Fallback",
        action_type="ai_analysis",
        description=(
            f"Classified as {category} | Priority: {ticket.priority} | "
            f"Sentiment: {analysis.sentiment} (confidence {int(analysis.confidence * 100)}%)."
        ),
        metadata={
            "source": analysis.analysis_source,
            "fallback_reason": analysis.fallback_reason,
            "outage_suspected": ticket.is_outage_suspected,
        },
    )
    if assigned_user:
        log_activity(
            db,
            ticket_id=ticket.id,
            actor_name="Workflow Engine",
            action_type="assigned",
            description=f"Assigned to {assigned_user.full_name} ({assigned_user.department}).",
        )
    if issue_group:
        log_activity(
            db,
            ticket_id=ticket.id,
            actor_name="Issue Detection",
            action_type="grouped",
            description=(
                f"Linked to issue group {issue_group.group_code}: {issue_group.title}."
                + (" Possible area-wide outage flagged." if issue_group.suspected_outage else "")
            ),
        )
    if ticket.is_escalated:
        log_activity(
            db,
            ticket_id=ticket.id,
            actor_name="Workflow Engine",
            action_type="escalated",
            description="Auto-escalated to management due to Critical priority / suspected outage.",
        )

    # 8. Notifications
    notify_ticket_created(db, ticket, assigned_user, issue_group, outage_detected)

    db.commit()
    db.refresh(ticket)
    return ticket, similar_tickets
