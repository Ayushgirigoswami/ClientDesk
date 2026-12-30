from __future__ import annotations

import json

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.config import get_settings
from app.database import get_db
from app.models import Notification, TicketActivity, User, ensure_utc, utcnow
from app.schemas import ActivityOut, NotificationOut
from app.security import get_current_user, require_roles
from app.services.analytics_service import build_dashboard_metrics
from app.services.workflow_engine import run_sla_sweep

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard & Operations"])


@router.get("/metrics")
def get_metrics(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    settings = get_settings()
    metrics = build_dashboard_metrics(db)
    if settings.is_neon:
        db_label = "Neon PostgreSQL"
    elif settings.is_postgres:
        db_label = "PostgreSQL"
    else:
        db_label = "SQLite (Local Mode)"
    metrics["system"] = {
        "ai_provider": "Groq API" if settings.groq_configured else "Rule-Based Fallback",
        "groq_model": settings.groq_model if settings.groq_configured else None,
        "database_type": db_label,
    }
    return metrics


@router.post("/sla-sweep")
def trigger_sla_sweep(
    db: Session = Depends(get_db),
    _user: User = Depends(require_roles("admin", "manager")),
) -> dict:
    return run_sla_sweep(db)


@router.get("/notifications", response_model=list[NotificationOut])
def list_notifications(
    unread_only: bool = Query(default=False),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
) -> list[NotificationOut]:
    query = db.query(Notification).options(joinedload(Notification.ticket))

    if current_user.role == "staff":
        query = query.filter(
            or_(
                Notification.recipient_user_id == current_user.id,
                Notification.recipient_role == "staff",
                Notification.recipient_role.is_(None),
            )
        )
    elif current_user.role == "manager":
        query = query.filter(
            or_(
                Notification.recipient_user_id == current_user.id,
                Notification.recipient_role.in_(["manager", "staff"]),
                Notification.recipient_role.is_(None),
            )
        )

    if unread_only:
        query = query.filter(Notification.is_read.is_(False))

    items = query.order_by(Notification.created_at.desc()).limit(50).all()
    return [
        NotificationOut(
            id=n.id,
            ticket_id=n.ticket_id,
            issue_group_id=n.issue_group_id,
            level=n.level,
            title=n.title,
            message=n.message,
            is_read=n.is_read,
            created_at=ensure_utc(n.created_at) or utcnow(),
            ticket_code=n.ticket.ticket_code if n.ticket else None,
        )
        for n in items
    ]


@router.post("/notifications/{notif_id}/read")
def mark_notification_read(
    notif_id: int,
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    notif = db.get(Notification, notif_id)
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found")
    notif.is_read = True
    db.commit()
    return {"ok": True}


@router.post("/notifications/read-all")
def mark_all_notifications_read(
    db: Session = Depends(get_db),
    _current_user: User = Depends(get_current_user),
) -> dict:
    db.query(Notification).filter(Notification.is_read.is_(False)).update({"is_read": True})
    db.commit()
    return {"ok": True}


@router.get("/audit-logs", response_model=list[ActivityOut])
def list_audit_logs(
    limit: int = Query(default=80, ge=1, le=200),
    action_type: str | None = Query(default=None),
    db: Session = Depends(get_db),
    _current_user: User = Depends(require_roles("admin", "manager")),
) -> list[ActivityOut]:
    query = db.query(TicketActivity).options(joinedload(TicketActivity.ticket))
    if action_type and action_type != "All":
        query = query.filter(TicketActivity.action_type == action_type)
    logs = query.order_by(TicketActivity.created_at.desc()).limit(limit).all()

    results = []
    for a in logs:
        meta = None
        if a.metadata_json:
            try:
                meta = json.loads(a.metadata_json)
            except json.JSONDecodeError:
                meta = None
        results.append(
            ActivityOut(
                id=a.id,
                ticket_id=a.ticket_id,
                ticket_code=a.ticket.ticket_code if a.ticket else None,
                actor_user_id=a.actor_user_id,
                actor_name=a.actor_name,
                action_type=a.action_type,
                description=a.description,
                metadata=meta,
                created_at=ensure_utc(a.created_at) or utcnow(),
            )
        )
    return results
