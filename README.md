# ClientDesk — AI-Powered Customer Support & Service Operations Platform

An enterprise-grade complaint management and service operations platform built for small and medium service businesses (such as local ISPs) to centralize multi-channel complaints, triage urgency with **Groq AI** (with automatic **rule-based fallback**), detect duplicate and area-wide outages, enforce SLAs, and monitor operations from a live dashboard.

---

## Core Modules

1. **Intelligent Ticket Management** — Create complaints across Phone, WhatsApp, Email, Walk-in, and Web; auto-generate unique IDs (`CD-1001`, ...); track `Open` → `In Progress` → `Resolved`; search and filter by status, priority, category, overdue, or outage flags.
2. **AI-Powered Complaint Analysis** — Uses the **Groq API** (`GROQ_API_KEY`, OpenAI-compatible chat completions) for fast structured JSON classification (category, priority, sentiment, summary, extracted entities, outage indicator, and suggested support reply). Seamlessly falls back to a deterministic Python rule engine whenever the API key is missing or Groq is unavailable.
3. **Intelligent Issue Detection** — Pluggable similarity engine (optional `sentence-transformers` or built-in TF-IDF + bigram cosine engine) that flags duplicate complaints and groups related complaints in the same service area into **`IssueGroup`** outage incidents (`INC-101`, ...).
4. **Workflow Automation** — Department load-balanced auto-assignment, priority-based SLA policies (`P1` 15m/2h, `P2` 1h/8h, `P3` 4h/24h, `P4` 8h/72h), live overdue checks, SLA sweep escalation, and real-time notifications.
5. **Management Dashboard** — Live KPIs, 7-day trend chart, category distribution, priority donut, sentiment mix, AI telemetry (Groq vs fallback), top affected areas, active outage banner, and priority action queue.
6. **Customer & Employee Management** — JWT authentication, bcrypt password hashing, RBAC (`admin`, `manager`, `staff`), customer directory with full complaint history, immutable audit timeline, and a **public customer ticket status tracker** (no login required).

---

## Architecture

```mermaid
flowchart LR
    A[Customer Complaint] --> B[FastAPI Backend]
    B --> C[Validate & Match Customer]
    C --> D{Groq AI Available?}
    D -- Yes --> E[Groq Structured Triage]
    D -- No --> F[Rule-Based Fallback]
    E --> G[Category, Priority, Sentiment & Reply]
    F --> G
    G --> H[Similarity & Outage Detection]
    H --> I[PostgreSQL / SQLite DB]
    I --> J[Auto-Assign & SLA Policy]
    J --> K[Notifications & Audit Logs]
    K --> L[Operations Dashboard]
```

## Database Schema (7 Tables)

- `users` — Staff accounts, departments, RBAC roles (`admin`, `manager`, `staff`)
- `customers` — Subscriber directory, service area, account numbers, plans
- `issue_groups` — Correlated complaints and area-wide outage incidents
- `tickets` — Core complaint tickets, AI metadata, similarity links, escalation state
- `ticket_activities` — Immutable audit trail & comments
- `sla_records` — First-response & resolution deadlines, breach status
- `notifications` — Alerts for assignments, critical escalations, SLA breaches, outages

---

## Quick Start (Local Mode — Zero External Setup)

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt

# 2. (Optional) Copy .env.example to .env and add your GROQ_API_KEY
copy .env.example .env

# 3. Run the server (auto-initializes DB & seeds demo ISP data)
.venv\Scripts\uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** in your browser.
Interactive API docs: **http://127.0.0.1:8000/docs**

### Optional Neural Embeddings (`sentence-transformers`)

```powershell
.venv\Scripts\pip install -r requirements-ml.txt
```

ClientDesk automatically detects and activates `all-MiniLM-L6-v2` when installed.

---

## Production / Portfolio Deployment (Docker + PostgreSQL)

```bash
# Set your Groq API key (optional) and start PostgreSQL + FastAPI
export GROQ_API_KEY="your-groq-api-key"
docker compose up --build
```

PostgreSQL 16 runs on port `5432` (internal Docker network) with persistent volume storage, and the FastAPI app serves both the REST API and web UI on port `8000`.

For live deployment on **Render** (free/paid Web Service + **Neon PostgreSQL** + Groq AI), see **[RENDER_DEPLOY.md](RENDER_DEPLOY.md)** (includes one-click `render.yaml` Blueprint).

For live deployment on **Hostinger VPS** (GitHub → Docker Compose → Nginx → free HTTPS SSL), see **[HOSTINGER_DEPLOY.md](HOSTINGER_DEPLOY.md)**.

---

## Demo Accounts

| Role | Email | Password | Permissions |
| --- | --- | --- | --- |
| **Admin** | `admin@clientdesk.io` | `admin123` | Full access, user/RBAC management, SLA sweep |
| **Manager** | `manager@clientdesk.io` | `manager123` | Operations dashboard, outage control, audit logs, SLA sweep |
| **Staff (NetOps)** | `priya@clientdesk.io` | `staff123` | Ticket triage, replies, customer directory |

---

## Running Tests

```powershell
.venv\Scripts\pytest
```

The test suite verifies authentication & RBAC, ticket CRUD, live Groq mock & rule-based fallback, similarity/duplicate/area outage grouping, SLA tracking & overdue escalation sweep, customer history, dashboard aggregations, and the public ticket tracker.

---

## Color System

| Role | Hex |
| --- | --- |
| Deep Navy | `#101828` |
| Primary Blue | `#1D4ED8` |
| Electric Cyan | `#38BDF8` |
| Background | `#F8FAFC` |
| Surface | `#FFFFFF` |
| Muted Text | `#64748B` |
| Critical / High / Medium / Low | `#DC2626` / `#EA580C` / `#D97706` / `#2563EB` |
| Resolved / In Progress | `#16A34A` / `#7C3AED` |
