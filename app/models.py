from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


def utcnow() -> datetime:
    """Return timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


def ensure_utc(dt: datetime | None) -> datetime | None:
    """Normalize SQLite naive datetimes back to timezone-aware UTC."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


class User(Base):
    """Staff accounts and RBAC roles (admin, manager, staff)."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(180), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[str] = mapped_column(String(30), nullable=False, default="staff")  # admin, manager, staff
    department: Mapped[str] = mapped_column(String(80), nullable=False, default="General Support")
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    created_tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="created_by", foreign_keys="Ticket.created_by_id"
    )
    assigned_tickets: Mapped[list["Ticket"]] = relationship(
        back_populates="assigned_to", foreign_keys="Ticket.assigned_to_id"
    )
    notifications: Mapped[list["Notification"]] = relationship(back_populates="recipient")


class Customer(Base):
    """Customer directory with area/account metadata for outage detection and history."""

    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    full_name: Mapped[str] = mapped_column(String(140), nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(180), unique=True, index=True, nullable=True)
    phone: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    account_number: Mapped[str | None] = mapped_column(String(60), unique=True, nullable=True)
    area: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="Central Zone")
    address: Mapped[str | None] = mapped_column(String(255), nullable=True)
    plan_name: Mapped[str | None] = mapped_column(String(80), nullable=True, default="Fiber Home 100")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)

    tickets: Mapped[list["Ticket"]] = relationship(back_populates="customer")


class IssueGroup(Base):
    """Groups related or duplicate complaints to identify common/area-wide service outages."""

    __tablename__ = "issue_groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    group_code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    category: Mapped[str] = mapped_column(String(60), nullable=False, default="Service Outage")
    area: Mapped[str | None] = mapped_column(String(100), index=True, nullable=True)
    severity: Mapped[str] = mapped_column(String(20), nullable=False, default="High")  # Critical, High, Medium, Low
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="Investigating")  # Investigating, Confirmed Outage, Resolved, Dismissed
    suspected_outage: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    tickets: Mapped[list["Ticket"]] = relationship(back_populates="issue_group")


class Ticket(Base):
    """Core customer complaint ticket with AI analysis, similarity links, and SLA tracking."""

    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticket_code: Mapped[str] = mapped_column(String(40), unique=True, index=True, nullable=False)

    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="RESTRICT"), nullable=False, index=True)
    created_by_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    assigned_to_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    issue_group_id: Mapped[int | None] = mapped_column(ForeignKey("issue_groups.id", ondelete="SET NULL"), nullable=True, index=True)
    duplicate_of_ticket_id: Mapped[int | None] = mapped_column(ForeignKey("tickets.id", ondelete="SET NULL"), nullable=True)

    channel: Mapped[str] = mapped_column(String(40), nullable=False, default="Web")  # Phone, WhatsApp, Email, Walk-in, Web
    area: Mapped[str] = mapped_column(String(100), index=True, nullable=False, default="Central Zone")
    subject: Mapped[str] = mapped_column(String(220), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)

    category: Mapped[str] = mapped_column(String(60), nullable=False, index=True, default="General")
    priority: Mapped[str] = mapped_column(String(20), nullable=False, index=True, default="Medium")  # Critical, High, Medium, Low
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False, default="Neutral")  # Negative, Neutral, Positive
    status: Mapped[str] = mapped_column(String(30), nullable=False, index=True, default="Open")  # Open, In Progress, Resolved

    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_entities_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    suggested_response: Mapped[str | None] = mapped_column(Text, nullable=True)
    analysis_source: Mapped[str] = mapped_column(String(40), nullable=False, default="rule_based_fallback")  # groq, rule_based_fallback
    analysis_confidence: Mapped[float] = mapped_column(Float, nullable=False, default=0.75)
    fallback_reason: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ai_raw_json: Mapped[str | None] = mapped_column(Text, nullable=True)

    is_outage_suspected: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    is_escalated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    similarity_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    embedding_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolution_notes: Mapped[str | None] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
    first_responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    customer: Mapped["Customer"] = relationship(back_populates="tickets")
    created_by: Mapped["User | None"] = relationship(back_populates="created_tickets", foreign_keys=[created_by_id])
    assigned_to: Mapped["User | None"] = relationship(back_populates="assigned_tickets", foreign_keys=[assigned_to_id])
    issue_group: Mapped["IssueGroup | None"] = relationship(back_populates="tickets")
    activities: Mapped[list["TicketActivity"]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan", order_by="TicketActivity.created_at.desc()"
    )
    sla_record: Mapped["SLARecord | None"] = relationship(
        back_populates="ticket", cascade="all, delete-orphan", uselist=False
    )
    notifications: Mapped[list["Notification"]] = relationship(
        back_populates="ticket", cascade="all, delete-orphan"
    )


class TicketActivity(Base):
    """Immutable audit timeline of ticket events, comments, AI runs, escalations, and updates."""

    __tablename__ = "ticket_activities"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    actor_name: Mapped[str] = mapped_column(String(120), nullable=False, default="System")
    action_type: Mapped[str] = mapped_column(String(50), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)

    ticket: Mapped["Ticket"] = relationship(back_populates="activities")


class SLARecord(Base):
    """SLA deadlines, response/resolution milestones, and breach tracking for each ticket."""

    __tablename__ = "sla_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    ticket_id: Mapped[int] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    policy_name: Mapped[str] = mapped_column(String(60), nullable=False)
    first_response_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    resolution_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    first_response_due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    resolution_due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    first_responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    first_response_breached: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    resolution_breached: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False, default="On Track")  # On Track, At Risk, Breached, Met
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    ticket: Mapped["Ticket"] = relationship(back_populates="sla_record")


class Notification(Base):
    """Operational alerts for critical tickets, SLA breaches, escalations, and outage detections."""

    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    recipient_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    recipient_role: Mapped[str | None] = mapped_column(String(30), nullable=True, index=True)
    ticket_id: Mapped[int | None] = mapped_column(ForeignKey("tickets.id", ondelete="CASCADE"), nullable=True)
    issue_group_id: Mapped[int | None] = mapped_column(ForeignKey("issue_groups.id", ondelete="CASCADE"), nullable=True)
    level: Mapped[str] = mapped_column(String(20), nullable=False, default="info")  # critical, warning, info, success
    title: Mapped[str] = mapped_column(String(160), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True, nullable=False)

    recipient: Mapped["User | None"] = relationship(back_populates="notifications")
    ticket: Mapped["Ticket | None"] = relationship(back_populates="notifications")
