from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.database import get_db
from app.models import Ticket, ensure_utc, utcnow
from app.schemas import PublicTrackOut
from app.services.workflow_engine import evaluate_sla_status

router = APIRouter(prefix="/api", tags=["Public & Health"])


@router.get("/health")
def health_check(db: Session = Depends(get_db)):
    settings = get_settings()
    try:
        db.execute(text("SELECT 1"))
        db_ok = True
    except Exception:
        db_ok = False

    payload = {
        "status": "ok" if db_ok else "degraded",
        "app": settings.app_name,
        "env": settings.app_env,
        "database": "postgresql" if settings.is_postgres else "sqlite",
        "database_ok": db_ok,
        "ai_mode": "groq" if settings.groq_configured else "rule_based_fallback",
    }
    return JSONResponse(status_code=200 if db_ok else 503, content=payload)


@router.get("/public/track", response_model=PublicTrackOut)
def public_track_ticket(
    ticket_code: str = Query(..., min_length=3, max_length=40),
    phone_last4: str | None = Query(default=None, max_length=10),
    db: Session = Depends(get_db),
) -> PublicTrackOut:
    """Customer-facing ticket tracker to reduce repetitive status follow-up calls."""
    code = ticket_code.strip().upper()
    ticket = (
        db.query(Ticket)
        .options(
            joinedload(Ticket.customer),
            joinedload(Ticket.sla_record),
            joinedload(Ticket.activities),
        )
        .filter(Ticket.ticket_code == code)
        .first()
    )
    if not ticket:
        raise HTTPException(status_code=404, detail="No ticket found with that Ticket ID")

    if phone_last4:
        digits = "".join(ch for ch in (ticket.customer.phone if ticket.customer else "") if ch.isdigit())
        if not digits.endswith(phone_last4.strip()):
            raise HTTPException(status_code=403, detail="Phone verification digits did not match")

    sla_status = "On Track"
    est_res = None
    if ticket.sla_record:
        sla_status, _, _ = evaluate_sla_status(ticket.sla_record, ticket.status)
        est_res = ensure_utc(ticket.sla_record.resolution_due_at)

    public_actions = {"created", "assigned", "updated", "escalated", "bulk_resolved", "grouped"}
    timeline = [
        {
            "action_type": a.action_type,
            "description": a.description,
            "timestamp": (ensure_utc(a.created_at) or utcnow()).isoformat(),
        }
        for a in ticket.activities
        if a.action_type in public_actions
    ]

    return PublicTrackOut(
        ticket_code=ticket.ticket_code,
        subject=ticket.subject,
        category=ticket.category,
        priority=ticket.priority,
        status=ticket.status,
        area=ticket.area,
        sla_status=sla_status,
        estimated_resolution_at=est_res,
        suspected_outage=ticket.is_outage_suspected,
        created_at=ensure_utc(ticket.created_at) or utcnow(),
        updated_at=ensure_utc(ticket.updated_at) or utcnow(),
        resolved_at=ensure_utc(ticket.resolved_at),
        timeline=timeline,
    )
