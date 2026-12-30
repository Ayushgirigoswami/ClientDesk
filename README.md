# ClientDesk — AI-Powered Customer Support & Service Operations Platform

[![Live Demo](https://img.shields.io/badge/Live%20Demo-clientdesk--2.onrender.com-1D4ED8?style=for-the-badge)](https://clientdesk-2.onrender.com/)
[![API Docs](https://img.shields.io/badge/Swagger%20Docs-%2Fdocs-38BDF8?style=for-the-badge)](https://clientdesk-2.onrender.com/docs)
[![CI](https://github.com/Ayushgirigoswami/ClientDesk/actions/workflows/ci.yml/badge.svg)](https://github.com/Ayushgirigoswami/ClientDesk/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-16A34A.svg)](LICENSE)

> **Live Application:** https://clientdesk-2.onrender.com/  
> **Interactive API Docs:** https://clientdesk-2.onrender.com/docs  
> **Health Check:** https://clientdesk-2.onrender.com/api/health  
> *(Note: Hosted on Render's free tier — first request after idle may take 15–30 seconds to wake up.)*

ClientDesk is an intelligent complaint management and service operations platform built for small and medium service-based businesses to centralize multi-channel complaints, triage urgency with **Groq AI** (with automatic **rule-based fallback**), detect duplicate and area-wide outages, enforce SLAs, and monitor support operations in real time.

---

## 1. Problem Statement

Small and medium-sized service companies receive customer complaints across multiple channels — **phone calls, WhatsApp messages, emails, walk-in requests, and web forms**. However, many teams still manage them manually using notebooks, spreadsheets, or disconnected chat tools.

This leads to critical operational failures:
- **Lost or forgotten complaints** across scattered channels.
- **Manual reading and categorization**, slowing down agents.
- **Delayed urgent responses**, leaving high-impact outages buried in the queue.
- **Duplicate complaints treated separately**, hiding larger common incidents.
- **Poor management visibility** into open, in-progress, resolved, or overdue tickets.
- **Repeat follow-up calls** from customers asking for status updates.

### Real-World Example: Local ISP (500+ Customers)

On a typical day:
- A customer **calls** saying their internet has completely stopped working since morning.
- Another sends a **WhatsApp message** reporting very slow speeds.
- **Five customers from the same area (Sector 14)** report that their connection is down.
- An employee records some complaints in Excel and misses others.
- The manager has **no centralized view** to detect the common outage, prioritize affected subscribers, or monitor SLA deadlines.

---

## 2. Our Solution

**ClientDesk** centralizes every complaint into a single AI-assisted service operations platform. Instead of passively storing tickets, ClientDesk **understands, prioritizes, correlates, assigns, and tracks** each complaint end-to-end:

1. **Ingests** complaints from Phone, WhatsApp, Email, Walk-in, or Web.
2. **Analyzes** text with **Groq LLM** (`openai/gpt-oss-20b`) — with automatic deterministic Python **rule-based fallback** when the API is unavailable.
3. **Assigns** category, priority, sentiment, concise summary, extracted entities, and a drafted support reply.
4. **Detects** similar/duplicate tickets and clusters **area-scoped outages** into `IssueGroup` incidents (`INC-101`, ...).
5. **Creates** unique ticket IDs (`CD-1001`, ...), auto-assigns agents by department workload, attaches SLA deadlines, and escalates critical/overdue issues.
6. **Updates** the management dashboard, audit timeline, notifications, and **public customer ticket tracker** in real time.

---

## 3. Tech Stack

| Layer | Technology | Purpose |
| --- | --- | --- |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Inline SVG Charts | Zero-dependency Enterprise SaaS SPA served by FastAPI |
| **Backend API** | Python 3.12 / 3.13, **FastAPI**, Uvicorn | REST APIs, Pydantic v2 validation, OpenAPI/Swagger docs |
| **Database** | **Neon PostgreSQL** (production) + **SQLite** (local/tests) | Persistent cloud relational database with auto-reconnect pooling |
| **ORM** | **SQLAlchemy 2.x** | 7 normalized relational models & transaction management |
| **AI / LLM** | **Groq API** (`openai/gpt-oss-20b`, JSON mode) | Fast structured complaint classification & reply drafting |
| **AI Fallback** | Deterministic Python Rule Engine | Reliable classification if `GROQ_API_KEY` is missing or fails |
| **NLP / Similarity** | Built-in **TF-IDF + Bigram Cosine** (+ optional `sentence-transformers`) | Duplicate detection & area-wide outage clustering |
| **Auth & Security** | **JWT** (`PyJWT`, HS256), **bcrypt**, HTTP security headers | Stateless authentication & role-based access (`admin`, `manager`, `staff`) |
| **Testing** | **Pytest** + FastAPI `TestClient` | Isolated API, AI fallback, outage grouping & SLA sweep tests |
| **CI/CD** | **GitHub Actions** (`.github/workflows/ci.yml`) | Automated `pytest`, JS syntax checks & Docker build on every push |
| **Hosting** | **Docker**, **Render** (live), **Hostinger VPS** (Nginx + Compose) | Reproducible containerized cloud deployment |

---

## 4. Core Features (6 Modules)

| Module | Highlights |
| --- | --- |
| **A. Intelligent Ticket Management** | Unique IDs (`CD-xxxx`), multi-channel intake, `Open` → `In Progress` → `Resolved` tracking, multi-filter search, comments & resolution notes |
| **B. AI-Powered Complaint Analysis** | Auto-classification (`Service Outage`, `Technical`, `Billing`, `Installation`, `Account`, `General`), urgency/priority detection, sentiment analysis, entity extraction, suggested support responses, **Live AI Triage Preview**, and rule-based fallback |
| **C. Intelligent Issue Detection** | Duplicate candidate flagging, semantic/TF-IDF similarity scoring, **area-scoped** outage clustering (`INC-xxx`), confirm outage workflow & bulk ticket resolution |
| **D. Workflow Automation** | Load-balanced department auto-assignment, priority-based SLA policies (`P1` 15m/2h, `P2` 1h/8h, `P3` 4h/24h, `P4` 8h/72h), live overdue tracking, SLA breach sweep with auto-escalation, and role-scoped notifications |
| **E. Management Dashboard** | Active outage alert banner, 6 KPIs, 7-day volume vs. resolution trend chart, category bars, priority & status donuts, sentiment mix, AI telemetry (`Groq` vs. `Rule Fallback`), top affected areas & priority action queue |
| **F. Customer, Staff & Public Tracker** | JWT login + RBAC (`Admin`, `Manager`, `Staff`), customer directory with full complaint history, immutable audit logs, and an **unauthenticated public ticket status tracker** to cut repeat calls |

---

## 5. System Architecture & Workflow Pipeline

### High-Level System Architecture

```mermaid
flowchart TB
    subgraph Client["Presentation Layer"]
        WEB["ClientDesk Web SPA (HTML/CSS/JS + SVG Charts)"]
        TRACK["Public Customer Ticket Tracker"]
    end

    subgraph API["API Layer — FastAPI on Render (Docker)"]
        MW["JWT Auth + RBAC + Security Headers + CORS"]
        ROUTERS["REST Routers: Auth · Tickets · Customers · Issues · Dashboard · Public"]
    end

    subgraph Core["Application / Business Logic Layer"]
        PIPE["8-Stage Ticket Ingestion Pipeline"]
        AI["AI Engine (Groq LLM / Rule Fallback)"]
        SIM["Issue Detection (TF-IDF / SentenceTransformers)"]
        WF["Workflow & SLA Engine"]
        AN["Analytics Engine"]
    end

    subgraph Data["Data & External Services"]
        NEON[("Neon PostgreSQL (SQLAlchemy Pooled)")]
        GROQ["Groq Cloud API (openai/gpt-oss-20b)"]
    end

    WEB & TRACK --> MW --> ROUTERS
    ROUTERS --> PIPE & AI & WF & AN
    PIPE --> AI & SIM & WF
    AI --> GROQ
    PIPE & WF & AN & ROUTERS --> NEON
```

### 8-Stage Complaint Processing Pipeline

```mermaid
flowchart LR
    A["1. Validate Input"] --> B["2. Match / Create Customer"]
    B --> C{"3. Groq AI Available?"}
    C -- Yes --> D["Groq JSON Triage"]
    C -- No --> E["Rule-Based Fallback"]
    D & E --> F["4. Similarity & Duplicate Check"]
    F --> G["5. Auto-Assign by Dept Load"]
    G --> H["6. Save Ticket (CD-xxxx)"]
    H --> I["7. Area-Scoped Outage Grouping"]
    I --> J["8. SLA Record + Escalation + Notify"]
```

### Database Schema (7 Tables)

| Table | Purpose |
| --- | --- |
| `users` | Staff accounts, departments, bcrypt hashes, RBAC roles |
| `customers` | Subscriber details, service area, plan & account numbers |
| `issue_groups` | Correlated complaints & area-wide outage incidents (`INC-xxx`) |
| `tickets` | Complaints, AI classification, sentiment, entities, similarity & escalation flags |
| `sla_records` | First-response & resolution deadlines, breach flags, live SLA status |
| `ticket_activities` | Immutable audit trail of ticket events, AI runs, comments & updates |
| `notifications` | Real-time alerts for assignments, critical escalations, SLA breaches & outages |

For deep architecture diagrams (ER diagram, sequence diagram, SLA state machine, and API matrix), read **[understand.md](understand.md)**.

---

## 6. Expected Impact & Evaluation Results

### Business Problem → Operational Improvement

| Business Problem | ClientDesk Improvement |
| --- | --- |
| Lost or forgotten complaints | Centralized multi-channel ticket tracking (`CD-xxxx`) |
| Manual complaint sorting | Automated AI triage via Groq LLM with rule-based fallback |
| Delayed urgent responses | Priority-based SLA policies (`P1`–`P4`) & auto-escalation |
| Isolated duplicate complaints | Similarity detection & area-scoped outage grouping (`INC-xxx`) |
| Poor management visibility | Real-time operations dashboard & active outage banners |
| Missed deadlines | Automated SLA monitoring, breach detection & manager alerts |
| Repetitive support replies | AI-generated draft responses + self-service public status tracker |

### Measurable Evaluation Metrics *(for post-deployment benchmarking)*

- **Classification accuracy (%)** — AI category & priority vs. human-labeled tickets
- **Ticket intake & triage latency** — time to log, classify, and assign a complaint
- **Duplicate detection precision** — % of flagged pairs confirmed as true duplicates
- **Average first-response time** — tracked live on the Operations Dashboard
- **Average resolution time** — tracked live on the Operations Dashboard
- **SLA compliance rate (%)** — tracked live across all SLA-monitored tickets
- **Fallback resilience** — 100% ticket creation continuity when the LLM API is unavailable

---

## Demo Accounts (Try Live!)

| Role | Email | Password | Access |
| --- | --- | --- | --- |
| **Admin** | `admin@clientdesk.io` | `admin123` | Full access, staff/RBAC management, SLA sweep |
| **Manager** | `manager@clientdesk.io` | `manager123` | Dashboard, outage control, audit logs, SLA sweep |
| **Staff (NetOps)** | `priya@clientdesk.io` | `staff123` | Ticket triage, replies, customer directory |

*(One-click demo account fill buttons are also available on the login screen. Try the **Track My Ticket** tab with `CD-1001`!)*

---

## Run Locally

```powershell
# 1. Create virtual environment & install dependencies
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt

# 2. Configure environment (optional: add GROQ_API_KEY and Neon DATABASE_URL)
copy .env.example .env

# 3. Start the server (auto-creates tables & seeds demo ISP data)
.venv\Scripts\uvicorn app.main:app --reload
```

Open **http://127.0.0.1:8000** (API docs: **http://127.0.0.1:8000/docs**).

### Optional Neural Embeddings

```powershell
.venv\Scripts\pip install -r requirements-ml.txt
```

### Run Tests

```powershell
.venv\Scripts\pytest
```

---

## Deployment & Docs

- **Live on Render (Neon PostgreSQL + Groq AI):** [RENDER_DEPLOY.md](RENDER_DEPLOY.md) & [render.yaml](render.yaml)
- **Self-Hosted Hostinger VPS (Docker Compose + Nginx + SSL):** [HOSTINGER_DEPLOY.md](HOSTINGER_DEPLOY.md)
- **Full System Architecture & Pipeline Deep Dive:** [understand.md](understand.md)

---

## Design Palette

| Purpose | Color | Hex |
| --- | --- | --- |
| Deep Navy / Primary Blue / Electric Cyan | Brand | `#101828` / `#1D4ED8` / `#38BDF8` |
| Background / Surface / Muted Text | Neutral | `#F8FAFC` / `#FFFFFF` / `#64748B` |
| Critical / High / Medium / Low | Priority | `#DC2626` / `#EA580C` / `#D97706` / `#2563EB` |
| Resolved / In Progress | Status | `#16A34A` / `#7C3AED` |

---

## License

Released under the [MIT License](LICENSE).
