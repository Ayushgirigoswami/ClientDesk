from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field

RoleType = Literal["admin", "manager", "staff"]
PriorityType = Literal["Critical", "High", "Medium", "Low"]
StatusType = Literal["Open", "In Progress", "Resolved"]
SentimentType = Literal["Negative", "Neutral", "Positive"]
ChannelType = Literal["Phone", "WhatsApp", "Email", "Walk-in", "Web"]


# --- Auth & Users ---

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=4, max_length=128)


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    role: RoleType = "staff"
    department: str = Field(default="General Support", max_length=80)


class UserUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: RoleType | None = None
    department: str | None = Field(default=None, max_length=80)
    is_active: bool | None = None


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str
    role: str
    department: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# --- Customers ---

class CustomerCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=140)
    email: EmailStr | None = None
    phone: str = Field(min_length=5, max_length=40)
    account_number: str | None = Field(default=None, max_length=60)
    area: str = Field(default="Central Zone", max_length=100)
    address: str | None = Field(default=None, max_length=255)
    plan_name: str | None = Field(default="Fiber Home 100", max_length=80)


class CustomerUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2, max_length=140)
    email: EmailStr | None = None
    phone: str | None = Field(default=None, min_length=5, max_length=40)
    area: str | None = Field(default=None, max_length=100)
    address: str | None = Field(default=None, max_length=255)
    plan_name: str | None = Field(default=None, max_length=80)


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: str | None
    phone: str
    account_number: str | None
    area: str
    address: str | None
    plan_name: str | None
    created_at: datetime
    ticket_count: int = 0
    open_ticket_count: int = 0


# --- AI Analysis ---

class AIAnalyzeRequest(BaseModel):
    subject: str = Field(default="", max_length=220)
    description: str = Field(min_length=5, max_length=5000)
    area: str | None = Field(default=None, max_length=100)
    channel: str | None = Field(default="Web", max_length=40)


class AIAnalysisResult(BaseModel):
    category: str
    priority: PriorityType
    sentiment: SentimentType
    summary: str
    is_outage_suspected: bool = False
    extracted_entities: dict[str, Any] = Field(default_factory=dict)
    suggested_response: str
    analysis_source: Literal["groq", "rule_based_fallback"]
    confidence: float
    fallback_reason: str | None = None
    similar_tickets: list[dict[str, Any]] = Field(default_factory=list)
    embedding_engine: str = "tfidf"


# --- SLA & Activities ---

class SLARecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    policy_name: str
    first_response_minutes: int
    resolution_minutes: int
    first_response_due_at: datetime
    resolution_due_at: datetime
    first_responded_at: datetime | None
    resolved_at: datetime | None
    first_response_breached: bool
    resolution_breached: bool
    status: str
    is_overdue: bool = False
    minutes_remaining: int = 0


class ActivityOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int
    ticket_code: str | None = None
    actor_user_id: int | None
    actor_name: str
    action_type: str
    description: str
    metadata: dict[str, Any] | None = None
    created_at: datetime


# --- Tickets ---

class TicketCreate(BaseModel):
    customer_id: int | None = None
    customer_name: str | None = Field(default=None, max_length=140)
    customer_phone: str | None = Field(default=None, max_length=40)
    customer_email: EmailStr | None = None
    channel: ChannelType = "Phone"
    area: str = Field(default="Central Zone", max_length=100)
    subject: str = Field(min_length=3, max_length=220)
    description: str = Field(min_length=5, max_length=5000)
    # Optional manual overrides (leave None to use AI analysis & auto-assignment)
    category_override: str | None = Field(default=None, max_length=60)
    priority_override: PriorityType | None = None
    assigned_to_id: int | None = None
    use_ai: bool = True


class TicketUpdate(BaseModel):
    status: StatusType | None = None
    priority: PriorityType | None = None
    category: str | None = Field(default=None, max_length=60)
    assigned_to_id: int | None = None
    area: str | None = Field(default=None, max_length=100)
    is_escalated: bool | None = None
    resolution_notes: str | None = Field(default=None, max_length=2000)
    first_response_sent: bool = False


class TicketCommentCreate(BaseModel):
    message: str = Field(min_length=2, max_length=3000)
    mark_first_response: bool = True


class TicketSummaryOut(BaseModel):
    id: int
    ticket_code: str
    subject: str
    channel: str
    area: str
    category: str
    priority: str
    sentiment: str
    status: str
    analysis_source: str
    is_outage_suspected: bool
    is_escalated: bool
    duplicate_of_ticket_id: int | None
    similarity_score: float | None
    issue_group_id: int | None
    issue_group_code: str | None = None
    customer_id: int
    customer_name: str
    customer_phone: str
    assigned_to_id: int | None
    assigned_to_name: str | None
    sla_status: str | None = None
    resolution_due_at: datetime | None = None
    is_overdue: bool = False
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None


class TicketDetailOut(TicketSummaryOut):
    description: str
    summary: str | None
    extracted_entities: dict[str, Any]
    suggested_response: str | None
    analysis_confidence: float
    fallback_reason: str | None
    resolution_notes: str | None
    first_responded_at: datetime | None
    customer: CustomerOut
    assigned_to: UserOut | None
    sla_record: SLARecordOut | None
    activities: list[ActivityOut] = Field(default_factory=list)
    related_tickets: list[dict[str, Any]] = Field(default_factory=list)


# --- Issue Groups ---

class IssueGroupUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=3, max_length=200)
    status: Literal["Investigating", "Confirmed Outage", "Resolved", "Dismissed"] | None = None
    severity: PriorityType | None = None
    suspected_outage: bool | None = None
    summary: str | None = Field(default=None, max_length=2000)
    resolve_linked_tickets: bool = False


class IssueGroupOut(BaseModel):
    id: int
    group_code: str
    title: str
    category: str
    area: str | None
    severity: str
    status: str
    suspected_outage: bool
    summary: str | None
    ticket_count: int
    open_ticket_count: int
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    tickets: list[dict[str, Any]] = Field(default_factory=list)


# --- Notifications ---

class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: int | None
    issue_group_id: int | None
    level: str
    title: str
    message: str
    is_read: bool
    created_at: datetime
    ticket_code: str | None = None


# --- Public Tracker ---

class PublicTrackOut(BaseModel):
    ticket_code: str
    subject: str
    category: str
    priority: str
    status: str
    area: str
    sla_status: str
    estimated_resolution_at: datetime | None
    suspected_outage: bool
    created_at: datetime
    updated_at: datetime
    resolved_at: datetime | None
    timeline: list[dict[str, Any]] = Field(default_factory=list)
