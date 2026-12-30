# ClientDesk — Complete System Understanding & Architecture Guide

> **AI-Powered Customer Support & Service Operations Platform**  
> Built for small and medium service-based businesses (such as local ISPs) to centralize multi-channel complaints, triage urgency with **Groq AI** (with deterministic rule-based fallback), detect duplicate and area-wide outages, enforce SLAs, and give managers real-time operational visibility.

---

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [Proposed Solution & Approach](#2-proposed-solution--approach)
3. [Technology Stack](#3-technology-stack)
4. [Project Structure & Modules](#4-project-structure--modules)
5. [System Architecture](#5-system-architecture)
6. [End-to-End Complaint Processing Pipeline](#6-end-to-end-complaint-processing-pipeline)
7. [Sequence Diagram: Ticket Lifecycle](#7-sequence-diagram-ticket-lifecycle)
8. [AI Triage Engine & Rule-Based Fallback](#8-ai-triage-engine--rule-based-fallback)
9. [Intelligent Issue Detection & Outage Clustering](#9-intelligent-issue-detection--outage-clustering)
10. [Workflow Automation, SLA Engine & Escalation](#10-workflow-automation-sla-engine--escalation)
11. [Database Design & ER Diagram](#11-database-design--er-diagram)
12. [Authentication, RBAC & Security Design](#12-authentication-rbac--security-design)
13. [REST API Reference](#13-rest-api-reference)
14. [Frontend Architecture & Design System](#14-frontend-architecture--design-system)
15. [Deployment Architecture (GitHub → Hostinger VPS)](#15-deployment-architecture-github--hostinger-vps)
16. [Evaluation & Benchmarking Metrics](#16-evaluation--benchmarking-metrics)

---

## 1. Problem Statement

Small and medium service-based companies receive customer complaints across **fragmented channels**: phone calls, WhatsApp messages, emails, walk-ins, and web forms. Many teams still track these manually using notebooks, spreadsheets, or disconnected chat threads.

### Core Operational Pain Points

| Pain Point | Operational Consequence |
| --- | --- |
| **Lost or forgotten complaints** | Unrecorded calls/messages lead to unresolved customers and churn. |
| **Manual reading & categorization** | Support agents waste time sorting technical vs. billing vs. installation issues. |
| **Delayed urgent response** | Critical service-down issues sit buried under low-urgency requests. |
| **Isolated duplicate reports** | Multiple customers reporting the same neighborhood outage are handled separately instead of as one incident. |
| **No management visibility** | Managers cannot easily track open, in-progress, resolved, or overdue tickets. |
| **Repeat follow-up calls** | Customers have no self-service way to check live complaint status. |

### Real-World Example: Local ISP (500+ Customers)

On a typical morning:
- Customer A **calls**: *"My internet has been completely down since morning. I cannot attend my office meetings."*
- Customer B sends a **WhatsApp message**: *"The internet speed is very slow today. Websites are taking too long to load."*
- Five customers from **Sector 14** report complete fiber loss.
- An agent logs some complaints in Excel and forgets others.
- Without a centralized operations platform, the ISP cannot quickly recognize the single upstream outage affecting Sector 14, prioritize impacted subscribers, or track SLA breaches.

---

## 2. Proposed Solution & Approach

**ClientDesk** replaces ad-hoc spreadsheets with a unified, AI-assisted service operations platform. Instead of passively storing tickets, it **understands, prioritizes, correlates, assigns, and monitors** every complaint automatically.

### Six Core Platform Modules

| Module | Purpose | Key Capabilities |
| --- | --- | --- |
| **A. Intelligent Ticket Management** | Centralized multi-channel ticketing | Unique ticket IDs (`CD-1001`, ...), status tracking (`Open` → `In Progress` → `Resolved`), search & multi-filter views, comments, resolution notes |
| **B. AI-Powered Complaint Analysis** | Automated triage & reply assistance | Category, priority, sentiment, concise summary, entity extraction, outage indicator, suggested reply draft via **Groq LLM**, with automatic rule-based fallback |
| **C. Intelligent Issue Detection** | Correlation & outage awareness | Duplicate detection, semantic/TF-IDF similarity matching, area-scoped `IssueGroup` outage clustering (`INC-101`, ...), confirm outage & bulk resolution |
| **D. Workflow Automation** | Consistent SLA & escalation handling | Load-balanced department auto-assignment, priority-based SLA policies, live overdue detection, SLA sweep escalation, operational notifications |
| **E. Management Dashboard** | Real-time operational visibility | KPIs, active outage alert banner, 7-day volume vs. resolution trend, category/priority/status/sentiment distributions, AI telemetry, top affected areas |
| **F. Customer, Staff & Public Self-Service** | Access control & transparency | JWT + bcrypt auth, RBAC (`admin`, `manager`, `staff`), customer complaint history, immutable audit timeline, unauthenticated public ticket tracker |

---

## 3. Technology Stack

| Layer | Technology | Role in ClientDesk |
| --- | --- | --- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Inline SVG Charts | Zero-dependency Enterprise SaaS SPA served directly by FastAPI |
| **Backend API** | Python 3.12 / 3.13, **FastAPI**, Uvicorn | High-performance async REST API, OpenAPI/Swagger docs, Pydantic v2 validation |
| **Database** | **PostgreSQL 16** (production) + **SQLite** (zero-setup local/test fallback) | Persistent relational storage with auto URL normalization (`postgres://` → `postgresql+psycopg2://`) |
| **ORM** | **SQLAlchemy 2.x** | Declarative models, eager loading, foreign keys, transaction management |
| **Primary AI / LLM** | **Groq API** (`openai/gpt-oss-20b`, OpenAI-compatible Chat Completions) | Fast structured JSON triage, entity extraction, outage detection & reply drafting |
| **AI Fallback** | Deterministic Python Rule Engine | Guarantees uninterrupted triage when `GROQ_API_KEY` is missing or Groq API fails/times out |
| **Similarity / NLP** | Built-in **TF-IDF + Bigram Cosine Similarity** (+ optional `sentence-transformers` `all-MiniLM-L6-v2`) | Duplicate detection & area-scoped outage clustering without heavy mandatory ML dependencies |
| **Auth & Security** | **JWT** (`PyJWT`, HS256), **bcrypt**, HTTP security headers | Stateless authentication, role-based access control, CORS policy, non-root container |
| **Testing** | **Pytest** + FastAPI `TestClient` + in-memory SQLite (`StaticPool`) | Automated tests for auth/RBAC, AI mock & fallback, outage grouping, SLA sweeps, public tracker |
| **CI/CD** | **GitHub Actions** (`.github/workflows/ci.yml`) | Runs pytest, JS syntax validation (`node --check`), and Docker build check on every push/PR |
| **Deployment** | **Docker**, **Docker Compose**, **Nginx**, **Certbot SSL** (Hostinger VPS) | Reproducible containerized production deployment with PostgreSQL healthchecks & HTTPS |

---

## 4. Project Structure & Modules

```text
clientdesk/
├── .github/
│   └── workflows/
│       └── ci.yml                 # Automated CI: pytest + JS syntax + Docker build
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI factory, lifespan (init_db + seed), CORS, security headers
│   ├── config.py                  # Env loader, DB URL normalization, Groq & threshold settings
│   ├── database.py                # SQLAlchemy engine, SessionLocal, Base, get_db dependency
│   ├── models.py                  # 7 ORM tables: User, Customer, IssueGroup, Ticket, TicketActivity, SLARecord, Notification
│   ├── schemas.py                 # Pydantic v2 request/response contracts
│   ├── security.py                # bcrypt password hashing, JWT sign/verify, RBAC dependencies
│   ├── seed.py                    # Realistic ISP demo seed (6 staff, 10 customers, 14 tickets, INC-101 outage)
│   ├── routers/
│   │   ├── auth.py                # /api/auth/login, /me, /users (RBAC admin create/update)
│   │   ├── tickets.py             # /api/tickets CRUD, /analyze-preview, filters, updates, comments
│   │   ├── customers.py           # /api/customers CRUD + customer complaint history
│   │   ├── issues.py              # /api/issues (IssueGroup) confirm outage, bulk resolve, unlink
│   │   ├── dashboard.py           # /api/dashboard/metrics, /sla-sweep, /notifications, /audit-logs
│   │   └── public.py              # /api/health (live DB check) + /api/public/track
│   ├── services/
│   │   ├── ai_engine.py           # Groq Chat Completions JSON triage + rule-based fallback
│   │   ├── issue_detection.py     # Optional SentenceTransformers + TF-IDF bigram cosine + outage grouping
│   │   ├── workflow_engine.py     # Auto-assignment, SLA policies/evaluation, escalation sweep, notifications
│   │   ├── ticket_service.py      # Full complaint ingestion pipeline orchestration
│   │   └── analytics_service.py   # Dashboard KPIs, SLA %, avg response/resolution, 7-day trends, AI telemetry
│   └── static/
│       ├── index.html             # SPA shell + inline SVG favicon
│       ├── css/styles.css         # ClientDesk Enterprise SaaS design system
│       └── js/
│           ├── api.js             # Fetch wrapper with JWT injection & 401 handling
│           ├── charts.js          # Zero-dependency SVG charts (trend, donut, bars)
│           └── app.js             # Full reactive UI, routing, drawers, modals, live AI preview
├── deploy/
│   └── nginx.conf                 # Hostinger VPS Nginx reverse-proxy template
├── tests/
│   ├── conftest.py                # Isolated in-memory SQLite + TestClient fixtures
│   └── test_clientdesk.py         # End-to-end API & engine tests
├── .dockerignore                  # Excludes secrets, .venv, local DBs, tests from image
├── .env.example                   # Clean configuration template (no secrets)
├── .gitattributes                 # LF line endings for Docker/Linux compatibility
├── .gitignore                     # Protects .env, *.db, .venv, caches
├── Dockerfile                     # Non-root Python 3.12-slim production image
├── docker-compose.yml             # PostgreSQL 16 + FastAPI orchestration with log rotation
├── HOSTINGER_DEPLOY.md            # Step-by-step GitHub → Hostinger VPS deployment guide
├── LICENSE                        # MIT License
├── pytest.ini                     # Pytest configuration
├── requirements.txt               # Core production dependencies
└── requirements-ml.txt            # Optional sentence-transformers neural embeddings
```

---

## 5. System Architecture

```mermaid
flowchart TB
    subgraph Presentation["Presentation Layer"]
        UI["Web SPA (HTML/CSS/JS + SVG Charts)"]
        PUB["Customer Public Ticket Tracker"]
    end

    subgraph Proxy["Edge / Proxy Layer (Production)"]
        NGX["Nginx Reverse Proxy + Let's Encrypt SSL"]
    end

    subgraph API["API Layer — FastAPI"]
        AUTH["Auth & RBAC Router (/api/auth)"]
        TKT["Tickets Router (/api/tickets)"]
        CUST["Customers Router (/api/customers)"]
        ISS["Issue Groups Router (/api/issues)"]
        DASH["Dashboard & Ops Router (/api/dashboard)"]
        PUBR["Public & Health Router (/api/public, /api/health)"]
        SEC["JWT + Security Headers + CORS Middleware"]
    end

    subgraph Logic["Application / Service Layer"]
        PIPE["Ticket Ingestion Pipeline (ticket_service.py)"]
        AI["AI Triage Engine (ai_engine.py)"]
        SIM["Issue Detection Engine (issue_detection.py)"]
        WF["Workflow & SLA Engine (workflow_engine.py)"]
        AN["Analytics Engine (analytics_service.py)"]
    end

    subgraph Data["Persistence Layer"]
        DB[("PostgreSQL 16 (Prod) / SQLite (Local)")]
    end

    subgraph External["External AI & Optional ML"]
        GROQ["Groq API (openai/gpt-oss-20b)"]
        ST["Optional Sentence Transformers"]
        RULES["Built-in Rule-Based Fallback"]
    end

    UI --> NGX
    PUB --> NGX
    NGX --> SEC
    SEC --> AUTH & TKT & CUST & ISS & DASH & PUBR

    TKT --> PIPE
    TKT --> AI
    PIPE --> AI
    PIPE --> SIM
    PIPE --> WF
    DASH --> AN
    DASH --> WF
    ISS --> WF

    AI --> GROQ
    AI -. "fallback on missing key / error" .-> RULES
    SIM -. "optional" .-> ST

    AUTH & CUST & ISS & PUBR & PIPE & WF & AN --> DB
```

---

## 6. End-to-End Complaint Processing Pipeline

Every complaint submitted via `POST /api/tickets` runs through an atomic 8-stage pipeline inside `create_ticket_pipeline()` ([ticket_service.py](file:///c:/Users/ayush/Desktop/clientdesk/app/services/ticket_service.py)):

```mermaid
flowchart TD
    A["1. Validate Request (Pydantic v2)"] --> B["2. Match or Create Customer (ID / Phone / Email)"]
    B --> C{"3. AI Triage Enabled & GROQ_API_KEY Set?"}
    C -- Yes --> D["Call Groq API (JSON mode, temp 0.15)"]
    D -- Success --> F["Structured Triage Result"]
    D -- Error / Timeout --> E["Rule-Based Fallback Classifier"]
    C -- No --> E
    E --> F

    F --> G["Apply Manual Overrides (if provided)"]
    G --> H["4. Compute Embedding (SentenceTransformers if installed) & TF-IDF Cosine Similarity"]
    H --> I{"Similarity >= 0.72?"}
    I -- Yes --> J["Flag duplicate_of_ticket_id & score"]
    I -- No --> K["Store top similarity score (>= 0.40)"]
    J --> L["5. Load-Balanced Auto-Assignment by Category → Department"]
    K --> L

    L --> M["6. Persist Ticket (unique CD-xxxx ID) & Initial Escalation Check"]
    M --> N["7. Evaluate Area-Scoped IssueGroup & Outage Detection"]
    N --> O{"Suspected Outage?"}
    O -- Yes --> P["Upgrade Priority → Critical & Escalate"]
    O -- No --> Q["Keep Assigned Priority"]
    P --> R["8. Create SLA Record + Audit Activities + Notifications"]
    Q --> R

    R --> S[("Commit Transaction & Return TicketDetailOut")]
```

### Stage-by-Stage Breakdown

1. **Validate & Resolve Customer** — Validates payload with Pydantic v2; matches existing customer by `customer_id`, `phone`, or `email`, or creates a new subscriber record with an auto-generated `ISP-xxxx` account number.
2. **AI Analysis (`groq` → `rule_based_fallback`)** — Determines `category`, `priority`, `sentiment`, 1-sentence `summary`, `is_outage_suspected`, `extracted_entities`, `suggested_response`, and `confidence`. Manual operator overrides take precedence if provided.
3. **Similarity & Duplicate Check** — Compares `{subject} {description}` against recent tickets (up to 200 within 7× outage window). Uses dense cosine similarity if embeddings exist, otherwise normalized **TF-IDF + bigram cosine similarity** with a `+0.08` contextual boost for matching service areas.
4. **Auto-Assignment** — Maps ticket category to preferred departments and picks the **active staff member with the fewest open/in-progress tickets**.
5. **Ticket Persistence** — Generates a unique sequential code (`CD-1001`, `CD-1002`, ...) and stores full AI metadata, similarity links, and escalation flags.
6. **Issue Grouping & Outage Clustering** — Links ticket to an existing active `IssueGroup` (area-scoped for outages so Sector 14 does not swallow Oak Ridge) or creates a new `INC-xxx` group when `>= OUTAGE_MIN_TICKETS` similar complaints occur in the same area within `OUTAGE_WINDOW_HOURS`.
7. **SLA Creation** — Creates the linked `SLARecord` with `first_response_due_at` and `resolution_due_at` deadlines based on the final ticket priority.
8. **Audit Trail & Notifications** — Appends structured `TicketActivity` rows (`created`, `ai_analysis`, `assigned`, `grouped`, `escalated`) and emits targeted `Notification` alerts to the assignee and managers.

---

## 7. Sequence Diagram: Ticket Lifecycle

```mermaid
sequenceDiagram
    actor Agent as Support Agent
    participant UI as ClientDesk SPA
    participant API as FastAPI Backend
    participant Groq as Groq LLM API
    participant Sim as Similarity Engine
    participant DB as PostgreSQL / SQLite
    actor Mgr as Manager

    Agent->>UI: Enter complaint & click "Preview AI Analysis"
    UI->>API: POST /api/tickets/analyze-preview (JWT)
    API->>Groq: Structured JSON prompt (Bearer key)
    alt Groq available
        Groq-->>API: Category, Priority, Sentiment, Entities, Reply Draft
    else Key missing / error / timeout
        API->>API: Run deterministic rule-based fallback
    end
    API->>Sim: Find similar/duplicate recent tickets
    Sim->>DB: Query recent tickets
    DB-->>Sim: Candidate records
    Sim-->>API: Ranked matches + scores
    API-->>UI: Live AI Triage Preview

    Agent->>UI: Click "Create Smart Ticket"
    UI->>API: POST /api/tickets (JWT)
    API->>DB: Insert Ticket, SLARecord, IssueGroup (if outage), Activities, Notifications
    DB-->>API: Committed TicketDetailOut
    API-->>UI: Ticket CD-xxxx created & triaged
    UI-->>Mgr: Outage / Critical alert badge in Topbar Notification Bell
```

---

## 8. AI Triage Engine & Rule-Based Fallback

Implemented in [ai_engine.py](file:///c:/Users/ayush/Desktop/clientdesk/app/services/ai_engine.py).

### Groq Integration Details
- **Endpoint**: `https://api.groq.com/openai/v1/chat/completions`
- **Auth**: `Authorization: Bearer <GROQ_API_KEY>` (header-based, never exposed in URLs or logs)
- **Model**: Configurable via `GROQ_MODEL` (default: `openai/gpt-oss-20b`)
- **Format**: `response_format: {"type": "json_object"}` with `temperature: 0.15`
- **Safety Guardrails**:
  - Category, priority, and sentiment are normalized strictly to allowed enums.
  - If `is_outage_suspected` is `true`, `Technical` is promoted to `Service Outage` and `Low`/`Medium` priority is promoted to `Critical`.
  - Any HTTP error, timeout, or malformed JSON automatically triggers `analyze_with_rules()` and records `fallback_reason`.

### Allowed Classification Schema

| Field | Allowed Values |
| --- | --- |
| `category` | `Service Outage`, `Technical`, `Billing`, `Installation`, `Account`, `General` |
| `priority` | `Critical`, `High`, `Medium`, `Low` |
| `sentiment` | `Negative`, `Neutral`, `Positive` |
| `analysis_source` | `groq`, `rule_based_fallback` |
| `extracted_entities` | `area`, `channel`, `devices_mentioned[]`, `impact[]`, `duration`, `speed_mentioned`, `amount_mentioned`, `outage_indicator` |

---

## 9. Intelligent Issue Detection & Outage Clustering

Implemented in [issue_detection.py](file:///c:/Users/ayush/Desktop/clientdesk/app/services/issue_detection.py).

### How Similarity Scoring Works
1. **Optional Neural Embeddings**: If `sentence-transformers` is installed ([requirements-ml.txt](file:///c:/Users/ayush/Desktop/clientdesk/requirements-ml.txt)), `all-MiniLM-L6-v2` generates normalized dense vectors and compares them via cosine similarity.
2. **Default TF-IDF + Bigram Cosine Engine** (zero external ML install required):
   - Lowercases, removes stopwords, and maps ISP domain synonyms (`wifi`/`broadband`/`connection` → `internet`, `neighbours`/`neighbourhood` → `neighbors`, `buffering`/`lagging` → `slow`, `invoice`/`refund` → `bill`/`charge`).
   - Adds **word bigrams** (e.g., `entire_area`, `red_los`) to capture phrase similarity.
   - Computes sublinear TF (`1 + log(tf)`) × smoothed IDF cosine similarity.
   - Adds `+0.08` contextual boost when both complaints come from the same service area (if base score `>= 0.25`).

### Default Thresholds (env-configurable)
| Variable | Default | Meaning |
| --- | --- | --- |
| `SIMILARITY_RELATED_THRESHOLD` | `0.40` | Minimum score to surface in related tickets |
| `SIMILARITY_DUPLICATE_THRESHOLD` | `0.72` | Marks ticket as duplicate candidate & eligible for grouping |
| `OUTAGE_MIN_TICKETS` | `2` | Minimum complaints in the same area to flag a suspected outage |
| `OUTAGE_WINDOW_HOURS` | `24` | Lookback window for active outage correlation |

### Area-Scoped Grouping Rule
To prevent unrelated outages from merging (e.g., a fiber cut in **Sector 14** absorbing a separate fiber cut in **Oak Ridge**), active suspected-outage `IssueGroup` records **only auto-join tickets from the matching service area**.

---

## 10. Workflow Automation, SLA Engine & Escalation

Implemented in [workflow_engine.py](file:///c:/Users/ayush/Desktop/clientdesk/app/services/workflow_engine.py).

### Category → Department Auto-Assignment

| Category | Primary Department | Fallback Department |
| --- | --- | --- |
| `Service Outage` | Network Operations | Technical Support |
| `Technical` | Technical Support | Network Operations |
| `Billing` | Billing & Accounts | General Support |
| `Installation` | Field Operations | Technical Support |
| `Account` | Billing & Accounts | General Support |
| `General` | General Support | Technical Support |

Within the chosen department, the engine selects the **active agent with the lowest count of unresolved tickets**.

### SLA Policy Matrix

| Priority | Policy Name | First Response SLA | Resolution SLA |
| --- | --- | --- | --- |
| **Critical** | P1 Critical Outage | 15 minutes | 2 hours |
| **High** | P2 High Urgency | 1 hour | 8 hours |
| **Medium** | P3 Standard Support | 4 hours | 24 hours |
| **Low** | P4 General Inquiry | 8 hours | 72 hours |

### Ticket & SLA State Machine

```mermaid
stateDiagram-v2
    [*] --> Open: Ticket Created (SLA: On Track)
    Open --> InProgress: Agent Starts Work / Replies (marks first_responded_at)
    Open --> Resolved: Resolved Directly
    InProgress --> Resolved: Issue Fixed (SLA: Met or Breached)
    Resolved --> Open: Reopened (clears resolved_at)

    note right of Open
      SLA Sweep checks deadlines:
      - Remaining <= 20% or FR overdue → At Risk
      - Past resolution_due_at → Breached + Auto-Escalate + Notify Managers
    end note
```

### Live SLA Sweep (`POST /api/dashboard/sla-sweep`)
Managers/Admins can trigger an overdue scan from the top bar. For every unresolved ticket:
- Updates `first_response_breached`, `resolution_breached`, and `status`.
- On first transition to `Breached`: creates a critical manager notification, appends an `sla_breach` activity, auto-sets `is_escalated = True`, and logs an `escalated` event.

---

## 11. Database Design & ER Diagram

Defined in [models.py](file:///c:/Users/ayush/Desktop/clientdesk/app/models.py) using SQLAlchemy 2.x (7 tables total).

```mermaid
erDiagram
    USERS ||--o{ TICKETS : "creates (created_by_id)"
    USERS ||--o{ TICKETS : "handles (assigned_to_id)"
    USERS ||--o{ NOTIFICATIONS : "receives"
    CUSTOMERS ||--o{ TICKETS : "submits"
    ISSUE_GROUPS ||--o{ TICKETS : "groups"
    TICKETS ||--o| SLA_RECORDS : "tracks"
    TICKETS ||--o{ TICKET_ACTIVITIES : "logs"
    TICKETS ||--o{ NOTIFICATIONS : "triggers"
    TICKETS ||--o| TICKETS : "duplicate_of"

    USERS {
        int id PK
        string full_name
        string email UK
        string password_hash
        string role
        string department
        bool is_active
        datetime created_at
    }

    CUSTOMERS {
        int id PK
        string full_name
        string email UK
        string phone
        string account_number UK
        string area
        string address
        string plan_name
        datetime created_at
    }

    ISSUE_GROUPS {
        int id PK
        string group_code UK
        string title
        string category
        string area
        string severity
        string status
        bool suspected_outage
        text summary
        datetime created_at
        datetime updated_at
        datetime resolved_at
    }

    TICKETS {
        int id PK
        string ticket_code UK
        int customer_id FK
        int created_by_id FK
        int assigned_to_id FK
        int issue_group_id FK
        int duplicate_of_ticket_id FK
        string channel
        string area
        string subject
        text description
        string category
        string priority
        string sentiment
        string status
        text summary
        text extracted_entities_json
        text suggested_response
        string analysis_source
        float analysis_confidence
        string fallback_reason
        bool is_outage_suspected
        bool is_escalated
        float similarity_score
        text embedding_json
        text resolution_notes
        datetime created_at
        datetime updated_at
        datetime first_responded_at
        datetime resolved_at
    }

    SLA_RECORDS {
        int id PK
        int ticket_id FK
        string policy_name
        int first_response_minutes
        int resolution_minutes
        datetime first_response_due_at
        datetime resolution_due_at
        datetime first_responded_at
        datetime resolved_at
        bool first_response_breached
        bool resolution_breached
        string status
    }

    TICKET_ACTIVITIES {
        int id PK
        int ticket_id FK
        int actor_user_id FK
        string actor_name
        string action_type
        text description
        text metadata_json
        datetime created_at
    }

    NOTIFICATIONS {
        int id PK
        int recipient_user_id FK
        string recipient_role
        int ticket_id FK
        int issue_group_id FK
        string level
        string title
        text message
        bool is_read
        datetime created_at
    }
```

---

## 12. Authentication, RBAC & Security Design

### Authentication Flow
- Passwords hashed with **bcrypt** (cost factor `12`).
- `POST /api/auth/login` verifies credentials and returns a signed HS256 **JWT** (`sub`, `role`, `email`, `iat`, `exp`).
- Frontend stores the token in `localStorage` and attaches `Authorization: Bearer <token>` on all protected requests.

### Role Permissions Matrix

| Capability | Staff | Manager | Admin |
| --- | :---: | :---: | :---: |
| View Dashboard & Metrics | Yes | Yes | Yes |
| Create, Filter, Update & Comment on Tickets | Yes | Yes | Yes |
| Run Live AI Triage Preview | Yes | Yes | Yes |
| View & Add Customers | Yes | Yes | Yes |
| Trigger SLA Overdue Sweep | — | Yes | Yes |
| Confirm Outage / Bulk Resolve / Unlink Issue Groups | — | Yes | Yes |
| Delete Tickets | — | Yes | Yes |
| View Global Audit Logs | — | Yes | Yes |
| Create / Activate / Deactivate Staff Accounts | — | — | Yes |

### Production Security Hardening
- **Security Headers** on every response: `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: strict-origin-when-cross-origin`, `Permissions-Policy`.
- **Safe CORS**: `allow_credentials` is disabled automatically when `CORS_ORIGINS=*`; restrict to exact HTTPS domains in production.
- **Non-Root Docker Container**: App runs as dedicated `appuser` inside `python:3.12-slim`.
- **Secret Protection**: `.env` and `*.db` are excluded by both `.gitignore` and `.dockerignore`; Groq key is passed only via HTTP `Authorization: Bearer` header.

---

## 13. REST API Reference

| Method | Endpoint | Auth / Role | Description |
| --- | --- | --- | --- |
| `GET` | `/api/health` | Public | Live health & DB connectivity check (`SELECT 1`), AI mode |
| `GET` | `/api/public/track` | Public | Customer ticket status lookup (`ticket_code`, optional `phone_last4`) |
| `POST` | `/api/auth/login` | Public | Authenticate staff and receive JWT |
| `GET` | `/api/auth/me` | Any Staff | Current authenticated user profile |
| `GET` | `/api/auth/users` | Any Staff | List staff members for assignment |
| `POST` | `/api/auth/users` | Admin | Create new staff account |
| `PATCH` | `/api/auth/users/{id}` | Admin | Update role, department, or active status |
| `POST` | `/api/tickets/analyze-preview` | Any Staff | Preview Groq/fallback triage + similar tickets before saving |
| `GET` | `/api/tickets` | Any Staff | List/search/filter tickets (`status`, `priority`, `category`, `area`, `overdue_only`, `outage_only`) |
| `POST` | `/api/tickets` | Any Staff | Execute full 8-stage ticket ingestion pipeline |
| `GET` | `/api/tickets/{id}` | Any Staff | Full ticket details, AI output, SLA, related tickets, timeline |
| `PATCH` | `/api/tickets/{id}` | Any Staff | Update status, priority, assignee, escalation, resolution notes |
| `POST` | `/api/tickets/{id}/comments` | Any Staff | Add note/reply (optionally records first response timestamp) |
| `DELETE` | `/api/tickets/{id}` | Manager / Admin | Delete ticket |
| `GET` | `/api/customers` | Any Staff | Search customer directory |
| `POST` | `/api/customers` | Any Staff | Register customer |
| `GET` | `/api/customers/{id}` | Any Staff | Customer profile + full complaint history |
| `PATCH` | `/api/customers/{id}` | Any Staff | Update customer profile |
| `GET` | `/api/issues` | Any Staff | List correlated `IssueGroup` records & outage clusters |
| `PATCH` | `/api/issues/{id}` | Manager / Admin | Confirm outage, update severity/status, or bulk-resolve linked tickets |
| `POST` | `/api/issues/{id}/unlink/{ticket_id}` | Manager / Admin | Detach a ticket from an issue group |
| `GET` | `/api/dashboard/metrics` | Any Staff | Real-time KPIs, trends, distributions, outage alerts, AI telemetry |
| `POST` | `/api/dashboard/sla-sweep` | Manager / Admin | Scan open tickets, mark breaches, escalate, notify |
| `GET` | `/api/dashboard/notifications` | Any Staff | Role/user-scoped operational notifications |
| `POST` | `/api/dashboard/notifications/{id}/read` | Any Staff | Mark notification as read |
| `POST` | `/api/dashboard/notifications/read-all` | Any Staff | Mark all notifications as read |
| `GET` | `/api/dashboard/audit-logs` | Manager / Admin | Global filterable activity & audit log |

Interactive Swagger documentation is available at `/docs` when `ENABLE_DOCS=true`.

---

## 14. Frontend Architecture & Design System

The frontend is a fast, zero-build-step SPA ([index.html](file:///c:/Users/ayush/Desktop/clientdesk/app/static/index.html), [styles.css](file:///c:/Users/ayush/Desktop/clientdesk/app/static/css/styles.css), [api.js](file:///c:/Users/ayush/Desktop/clientdesk/app/static/js/api.js), [charts.js](file:///c:/Users/ayush/Desktop/clientdesk/app/static/js/charts.js), [app.js](file:///c:/Users/ayush/Desktop/clientdesk/app/static/js/app.js)) with custom inline SVG charts (no external CDN dependencies that could break offline or behind firewalls).

### Views
- **Login & Public Ticket Tracker** (split-screen SaaS hero + demo account quick-fill + customer tracker tab)
- **Operations Dashboard** (active outage banner, 6 KPI cards, 7-day trend chart, category bars, priority & status donuts, sentiment chips, AI telemetry, priority action queue)
- **New Complaint + Live AI Triage** (quick demo scenarios, live Groq/fallback preview panel, extracted entities, copyable reply draft, similar/duplicate ticket cards, optional manual overrides)
- **All Tickets + Slide-Over Detail Drawer** (multi-filter search table, AI analysis card, related tickets, SLA countdown, workflow controls, comments, activity timeline)
- **Issue Groups & Outages** (cluster cards with severity, linked tickets, Confirm Outage, Resolve All Linked Tickets, Unlink)
- **Customers Directory** (searchable table + complaint history modal + Add Customer modal)
- **Staff & Roles** (Admin/Manager view with Add Staff & Activate/Deactivate)
- **Audit Logs** (Admin/Manager immutable activity feed filtered by event type)

### Brand & Semantic Color Palette

| Purpose | Color Name | Hex |
| --- | --- | --- |
| Navigation / Headers | Deep Navy | `#101828` |
| Primary Actions | Primary Blue | `#1D4ED8` |
| AI Highlights / Accents | Electric Cyan | `#38BDF8` |
| App Background | Cool Light | `#F8FAFC` |
| Cards / Surfaces | Pure White | `#FFFFFF` |
| Secondary Text | Muted Slate | `#64748B` |
| Critical Priority / Breach | Red | `#DC2626` |
| High Priority | Orange | `#EA580C` |
| Medium Priority / At Risk | Amber | `#D97706` |
| Low Priority | Blue | `#2563EB` |
| Resolved / SLA Met | Green | `#16A34A` |
| In Progress | Violet | `#7C3AED` |

---

## 15. Deployment Architecture (GitHub → Hostinger VPS)

```mermaid
flowchart LR
    DEV["Local Dev (VS Code + SQLite)"] -->|"git push main"| GH["GitHub Repository"]
    GH --> CI["GitHub Actions CI (pytest + JS check + docker build)"]
    GH -->|"git pull"| VPS["Hostinger VPS (Ubuntu + Docker)"]

    subgraph VPSBOX["Hostinger VPS Runtime"]
        SSL["Certbot Let's Encrypt HTTPS"] --> NGX["Nginx Reverse Proxy (:80 / :443)"]
        NGX --> APP["ClientDesk Container (FastAPI + Uvicorn, :8000)"]
        APP --> PG[("PostgreSQL 16 Container (pgdata volume)")]
    end

    APP -->|"HTTPS Bearer Auth"| GROQ["Groq Cloud API"]
```

For exact commands, firewall setup, SSL issuance, and PostgreSQL backup commands, see [HOSTINGER_DEPLOY.md](file:///c:/Users/ayush/Desktop/clientdesk/HOSTINGER_DEPLOY.md).

---

## 16. Evaluation & Benchmarking Metrics

These are the measurable criteria to benchmark after deployment with real or test complaint datasets (not pre-claimed results):

| Metric | How to Measure |
| --- | --- |
| **Classification Accuracy (%)** | Compare `ticket.category` and `ticket.priority` against human-labeled validation tickets |
| **Intake & Triage Latency** | Measure time from complaint submission to created ticket (compare Groq vs. manual tagging) |
| **Duplicate Detection Precision** | Measure % of flagged `duplicate_of_ticket_id` pairs confirmed as true duplicates |
| **Outage Detection Lead Time** | Time difference between first affected complaint and `IssueGroup` creation |
| **Average First-Response Time** | Mean(`first_responded_at - created_at`) — already tracked in `/api/dashboard/metrics` |
| **Average Resolution Time** | Mean(`resolved_at - created_at`) — already tracked in `/api/dashboard/metrics` |
| **SLA Compliance Rate (%)** | `(SLA Met + On Track + At Risk) / Total SLA-Tracked Tickets × 100` |
| **Fallback Resilience** | Confirm 100% ticket creation success when `GROQ_API_KEY` is blank or unreachable |
