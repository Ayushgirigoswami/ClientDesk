/* ClientDesk — Enterprise SaaS Frontend Application */

const ICONS = {
  logo: `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2L3 7v10l9 5 9-5V7l-9-5z"/><path d="M12 22V12"/><path d="M21 7l-9 5-9-5"/></svg>`,
  dashboard: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/></svg>`,
  ticket: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/></svg>`,
  plus: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>`,
  spark: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3l1.9 5.8a2 2 0 0 0 1.3 1.3L21 12l-5.8 1.9a2 2 0 0 0-1.3 1.3L12 21l-1.9-5.8a2 2 0 0 0-1.3-1.3L3 12l5.8-1.9a2 2 0 0 0 1.3-1.3L12 3z"/></svg>`,
  outage: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>`,
  users: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>`,
  shield: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>`,
  history: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>`,
  bell: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.73 21a2 2 0 0 1-3.46 0"/></svg>`,
  search: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>`,
  logout: `<svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>`,
  refresh: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>`,
  close: `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>`,
  copy: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg>`,
};

const PRIORITY_COLORS = {
  Critical: "#DC2626",
  High: "#EA580C",
  Medium: "#D97706",
  Low: "#2563EB",
};

const STATUS_COLORS = {
  Open: "#1D4ED8",
  "In Progress": "#7C3AED",
  Resolved: "#16A34A",
};

const SAMPLE_COMPLAINTS = [
  {
    label: "Area-Wide Outage",
    channel: "WhatsApp",
    area: "Sector 14",
    subject: "Entire Sector 14 has no internet connection",
    description:
      "Internet is not working in our entire area of Sector 14 since morning. Several neighbours are facing the exact same outage and nobody can work from home.",
  },
  {
    label: "Slow Speed",
    channel: "Phone",
    area: "Green Valley",
    subject: "Internet speed is extremely slow today",
    description:
      "The internet speed is very slow today, barely 4 Mbps on a 100 Mbps plan. Websites are taking too long to load and video calls keep buffering.",
  },
  {
    label: "Billing Double Charge",
    channel: "Email",
    area: "North Park",
    subject: "Double charged Rs. 1499 on monthly bill",
    description:
      "I checked my bank statement and I was double charged Rs. 1499 for my monthly fiber invoice. Please verify the duplicate payment and refund urgently.",
  },
];

const State = {
  user: null,
  authTab: "login",
  view: "dashboard",
  health: null,
  metrics: null,
  tickets: [],
  ticketFilters: { search: "", status: "All", priority: "All", category: "All", overdue_only: false, outage_only: false },
  customers: [],
  users: [],
  issues: [],
  notifications: [],
  auditLogs: [],
  notifOpen: false,
  aiPreview: null,
  activeTicket: null,
  modal: null,
  trackResult: null,
  trackError: null,
};

function esc(val) {
  if (val === null || val === undefined) return "";
  return String(val)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function initials(name) {
  return (name || "CD")
    .split(/\s+/)
    .slice(0, 2)
    .map((s) => s[0] || "")
    .join("")
    .toUpperCase();
}

function fmtDate(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleString(undefined, { month: "short", day: "numeric", hour: "2-digit", minute: "2-digit" });
}

function relTime(iso) {
  if (!iso) return "";
  const mins = Math.round((Date.now() - new Date(iso).getTime()) / 60000);
  if (mins < 1) return "just now";
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  return `${Math.round(hrs / 24)}d ago`;
}

function priorityBadge(p) {
  const cls = { Critical: "badge-critical", High: "badge-high", Medium: "badge-medium", Low: "badge-low" }[p] || "badge-neutral";
  return `<span class="badge ${cls}">${esc(p)}</span>`;
}

function statusBadge(s) {
  const cls = { Open: "badge-open", "In Progress": "badge-progress", Resolved: "badge-resolved" }[s] || "badge-neutral";
  return `<span class="badge ${cls}">${esc(s)}</span>`;
}

function slaBadge(slaStatus, overdue) {
  if (overdue || slaStatus === "Breached") return `<span class="badge badge-critical">SLA Breached</span>`;
  if (slaStatus === "At Risk") return `<span class="badge badge-medium">SLA At Risk</span>`;
  if (slaStatus === "Met") return `<span class="badge badge-resolved">SLA Met</span>`;
  return `<span class="badge badge-neutral">On Track</span>`;
}

function sentimentBadge(s) {
  const cls = { Negative: "badge-critical", Positive: "badge-resolved", Neutral: "badge-neutral" }[s] || "badge-neutral";
  return `<span class="badge ${cls}">${esc(s)}</span>`;
}

function toast(message, type = "info") {
  const container = document.getElementById("toast-container");
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = message;
  container.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transition = "opacity 0.25s";
    setTimeout(() => el.remove(), 260);
  }, 3400);
}

function canManage() {
  return State.user && (State.user.role === "admin" || State.user.role === "manager");
}

function isAdmin() {
  return State.user && State.user.role === "admin";
}

window.onUnauthorized = () => {
  API.setToken(null);
  State.user = null;
  render();
};

async function init() {
  try {
    State.health = await API.health();
  } catch {
    State.health = { ai_mode: "rule_based_fallback", database: "sqlite" };
  }

  if (API.getToken()) {
    try {
      State.user = await API.me();
      await loadCoreData();
    } catch {
      API.setToken(null);
      State.user = null;
    }
  }
  render();
}

async function loadCoreData() {
  const [metrics, tickets, customers, users, issues, notifications] = await Promise.all([
    API.metrics(),
    API.tickets(State.ticketFilters),
    API.customers(),
    API.users(),
    API.issues(),
    API.notifications(),
  ]);
  State.metrics = metrics;
  State.tickets = tickets;
  State.customers = customers;
  State.users = users;
  State.issues = issues;
  State.notifications = notifications;
  if (canManage() && State.view === "audit") {
    State.auditLogs = await API.auditLogs();
  }
}

async function navigate(view) {
  State.view = view;
  State.notifOpen = false;
  if (view === "dashboard") State.metrics = await API.metrics();
  if (view === "tickets") State.tickets = await API.tickets(State.ticketFilters);
  if (view === "issues") State.issues = await API.issues();
  if (view === "customers") State.customers = await API.customers();
  if (view === "staff") State.users = await API.users();
  if (view === "audit" && canManage()) State.auditLogs = await API.auditLogs();
  if (view === "new-ticket") {
    if (!State.customers.length) State.customers = await API.customers();
  }
  render();
}

async function openTicket(ticketId) {
  try {
    State.activeTicket = await API.ticketDetail(ticketId);
    State.modal = "ticket-drawer";
    State.notifOpen = false;
    render();
  } catch (err) {
    toast(err.message, "error");
  }
}

/* ---------------- Render Router ---------------- */
function render() {
  const root = document.getElementById("app");
  if (!State.user) {
    root.innerHTML = renderAuthScreen();
    bindAuthEvents();
    return;
  }

  root.innerHTML = `
    <div class="shell">
      ${renderSidebar()}
      <div class="main-area">
        ${renderTopbar()}
        <main class="content">
          ${renderCurrentView()}
        </main>
      </div>
    </div>
    ${renderModalLayer()}
  `;
  bindShellEvents();
  bindViewEvents();
}

/* ---------------- Auth & Public Tracker Screen ---------------- */
function renderAuthScreen() {
  const aiLabel = State.health && State.health.ai_mode === "groq"
    ? "Groq AI Connected"
    : "Rule-Based AI Fallback Ready";

  return `
    <div class="auth-screen">
      <section class="auth-hero">
        <div class="brand-mark">
          <div class="brand-icon">${ICONS.logo}</div>
          <span>ClientDesk</span>
        </div>

        <div>
          <h1>Intelligent support operations, <span class="accent-cyan">automated end-to-end.</span></h1>
          <p class="lead">
            Centralize multi-channel complaints, classify urgency with AI, detect area-wide outages before they escalate, and keep SLA targets on track.
          </p>
          <div class="hero-features">
            <div class="hero-feature">
              <strong>AI Triage & Fallback</strong>
              <span>Auto-classifies category, priority, sentiment, and drafts replies via Groq LLM or local rules.</span>
            </div>
            <div class="hero-feature">
              <strong>Outage Detection</strong>
              <span>Clusters duplicate and area-based complaints into actionable incident groups.</span>
            </div>
            <div class="hero-feature">
              <strong>Workflow & SLA Engine</strong>
              <span>Auto-assigns departments, monitors deadlines, and escalates breaches in real time.</span>
            </div>
            <div class="hero-feature">
              <strong>Operations Analytics</strong>
              <span>Live visibility into backlog, resolution speed, SLA compliance, and recurring issues.</span>
            </div>
          </div>
        </div>

        <div class="hero-footer">
          <span>● ${esc(aiLabel)}</span>
          <span>• Enterprise SaaS Platform</span>
        </div>
      </section>

      <section class="auth-panel">
        <div class="auth-card">
          <div class="auth-tabs">
            <button class="auth-tab ${State.authTab === "login" ? "active" : ""}" data-auth-tab="login">Staff Sign In</button>
            <button class="auth-tab ${State.authTab === "track" ? "active" : ""}" data-auth-tab="track">Track My Ticket</button>
          </div>

          ${State.authTab === "login" ? renderLoginCard() : renderPublicTrackerCard()}
        </div>
      </section>
    </div>
  `;
}

function renderLoginCard() {
  return `
    <h2>Welcome back</h2>
    <p class="muted small" style="margin:0 0 20px;">Sign in to access your ClientDesk support workspace.</p>
    <div id="login-error" class="alert-inline error hidden"></div>
    <form id="login-form">
      <div class="form-group">
        <label for="login-email">Work Email</label>
        <input id="login-email" class="input" type="email" placeholder="manager@clientdesk.io" required />
      </div>
      <div class="form-group">
        <label for="login-password">Password</label>
        <input id="login-password" class="input" type="password" placeholder="••••••••" required />
      </div>
      <button type="submit" class="btn btn-primary btn-block" style="padding:10px;">Sign In to ClientDesk</button>
    </form>

    <div class="demo-accounts">
      <div class="muted small" style="font-weight:600;">Quick Demo Accounts (click to fill)</div>
      <div class="demo-chips">
        <button type="button" class="demo-chip" data-demo-email="admin@clientdesk.io" data-demo-pass="admin123">
          <strong>Admin</strong><span>Full Access</span>
        </button>
        <button type="button" class="demo-chip" data-demo-email="manager@clientdesk.io" data-demo-pass="manager123">
          <strong>Manager</strong><span>Ops & SLA</span>
        </button>
        <button type="button" class="demo-chip" data-demo-email="priya@clientdesk.io" data-demo-pass="staff123">
          <strong>Staff</strong><span>NetOps Agent</span>
        </button>
      </div>
    </div>
  `;
}

function renderPublicTrackerCard() {
  const res = State.trackResult;
  return `
    <h2>Track Complaint Status</h2>
    <p class="muted small" style="margin:0 0 18px;">Enter your Ticket ID (e.g. <span class="mono">CD-1001</span>) to check live progress without calling support.</p>
    ${State.trackError ? `<div class="alert-inline error">${esc(State.trackError)}</div>` : ""}
    <form id="public-track-form">
      <div class="form-group">
        <label for="track-code">Ticket ID</label>
        <input id="track-code" class="input mono" type="text" placeholder="CD-1001" value="${res ? esc(res.ticket_code) : ""}" required />
      </div>
      <div class="form-group">
        <label for="track-phone">Phone Last 4 Digits (optional verification)</label>
        <input id="track-phone" class="input" type="text" maxlength="4" placeholder="4101" />
      </div>
      <button type="submit" class="btn btn-primary btn-block">Check Live Status</button>
    </form>

    ${res ? `
      <div style="margin-top:18px;padding-top:16px;border-top:1px solid var(--border);">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
          <strong class="mono">${esc(res.ticket_code)}</strong>
          ${statusBadge(res.status)}
        </div>
        <div style="font-weight:600;color:var(--navy);margin-bottom:6px;">${esc(res.subject)}</div>
        <div class="muted small" style="margin-bottom:10px;">${esc(res.area)} • ${esc(res.category)} • SLA: ${esc(res.sla_status)}</div>
        ${res.suspected_outage ? `<div class="alert-inline error">Part of an active area-wide service investigation. Engineers are working to restore service.</div>` : ""}
        <div class="timeline" style="max-height:170px;overflow-y:auto;">
          ${(res.timeline || []).map(item => `
            <div class="timeline-item">
              <div class="timeline-dot ${esc(item.action_type)}"></div>
              <div class="timeline-content">
                <div style="font-size:12px;color:var(--text);">${esc(item.description)}</div>
                <div class="muted" style="font-size:11px;margin-top:2px;">${fmtDate(item.timestamp)}</div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>
    ` : ""}
  `;
}

/* ---------------- Shell: Sidebar & Topbar ---------------- */
function renderSidebar() {
  const activeOutages = (State.metrics && State.metrics.kpis.active_outage_groups) || 0;
  const openTickets = (State.metrics && (State.metrics.kpis.open_tickets + State.metrics.kpis.in_progress_tickets)) || 0;

  const navBtn = (id, icon, label, badge = "") => `
    <button class="nav-item ${State.view === id ? "active" : ""}" data-nav="${id}">
      ${ICONS[icon]}
      <span>${label}</span>
      ${badge ? `<span class="nav-badge">${badge}</span>` : ""}
    </button>
  `;

  return `
    <aside class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-icon" style="width:32px;height:32px;">${ICONS.logo}</div>
        <div>
          <div style="font-weight:700;font-size:16px;letter-spacing:-0.02em;line-height:1.1;">ClientDesk</div>
          <div style="font-size:10.5px;color:#38BDF8;font-weight:600;letter-spacing:0.04em;">SERVICE OPS AI</div>
        </div>
      </div>

      <nav class="sidebar-nav">
        <div class="nav-section">Operations</div>
        ${navBtn("dashboard", "dashboard", "Dashboard")}
        ${navBtn("new-ticket", "spark", "New Complaint")}
        ${navBtn("tickets", "ticket", "All Tickets", openTickets > 0 ? openTickets : "")}
        ${navBtn("issues", "outage", "Issue Groups", activeOutages > 0 ? activeOutages : "")}

        <div class="nav-section">Directory</div>
        ${navBtn("customers", "users", "Customers")}
        ${canManage() ? navBtn("staff", "shield", "Staff & Roles") : ""}
        ${canManage() ? navBtn("audit", "history", "Audit Logs") : ""}
      </nav>

      <div class="sidebar-footer">
        <div class="user-pill">
          <div class="avatar">${initials(State.user.full_name)}</div>
          <div class="user-meta">
            <strong>${esc(State.user.full_name)}</strong>
            <span>${esc(State.user.role)} • ${esc(State.user.department)}</span>
          </div>
          <button class="btn-ghost" id="logout-btn" title="Sign Out" style="color:#94a3b8;">${ICONS.logout}</button>
        </div>
      </div>
    </aside>
  `;
}

function renderTopbar() {
  const titles = {
    dashboard: ["Operations Dashboard", "Real-time complaint analytics, outage alerts, and SLA compliance"],
    "new-ticket": ["Register Complaint", "AI-powered triage, sentiment detection, and duplicate check"],
    tickets: ["Ticket Management", "Search, filter, assign, escalate, and resolve customer complaints"],
    issues: ["Issue Groups & Outages", "Correlated complaints and area-wide service disruption tracking"],
    customers: ["Customer Directory", "Subscriber profiles and full complaint history"],
    staff: ["Staff & Role Management", "Administer departments, agents, and role-based access"],
    audit: ["Audit Logs", "Immutable operational history across all tickets and workflows"],
  };
  const [title, sub] = titles[State.view] || ["ClientDesk", ""];
  const unread = State.notifications.filter((n) => !n.is_read).length;
  const sys = (State.metrics && State.metrics.system) || {};
  const isGroq = sys.ai_provider === "Groq API";

  return `
    <header class="topbar">
      <div class="topbar-title">
        <h1>${esc(title)}</h1>
        <p>${esc(sub)}</p>
      </div>
      <div class="topbar-actions">
        <span class="ai-status-pill ${isGroq ? "" : "fallback"}" title="Configure GROQ_API_KEY in .env to enable live Groq LLM triage">
          <span class="status-dot"></span>
          ${isGroq ? `Groq: ${esc(sys.groq_model || "Active")}` : "AI: Rule Fallback"}
        </span>
        ${canManage() ? `<button class="btn btn-secondary btn-sm" id="sla-sweep-btn">${ICONS.refresh} SLA Sweep</button>` : ""}
        <button class="btn btn-primary btn-sm" data-nav="new-ticket">${ICONS.plus} New Ticket</button>
        <div class="notif-wrapper">
          <button class="icon-btn" id="notif-toggle" aria-label="Notifications">
            ${ICONS.bell}
            ${unread > 0 ? `<span class="notif-count">${unread > 9 ? "9+" : unread}</span>` : ""}
          </button>
          ${State.notifOpen ? renderNotifDropdown() : ""}
        </div>
      </div>
    </header>
  `;
}

function renderNotifDropdown() {
  return `
    <div class="notif-dropdown">
      <div class="notif-head">
        <strong style="font-size:13.5px;">Notifications</strong>
        <button class="btn btn-ghost btn-sm" id="notif-read-all">Mark all read</button>
      </div>
      ${State.notifications.length ? State.notifications.slice(0, 15).map((n) => `
        <div class="notif-item ${n.is_read ? "" : "unread"}" data-notif-id="${n.id}" data-notif-ticket="${n.ticket_id || ""}">
          <div style="display:flex;justify-content:space-between;gap:8px;">
            <strong>${esc(n.title)}</strong>
            <span class="muted" style="font-size:11px;white-space:nowrap;">${relTime(n.created_at)}</span>
          </div>
          <p>${esc(n.message)}</p>
          ${n.ticket_code ? `<span class="badge badge-cyan">${esc(n.ticket_code)}</span>` : ""}
        </div>
      `).join("") : `<div class="empty-state" style="padding:24px;">All caught up!</div>`}
    </div>
  `;
}

function renderCurrentView() {
  switch (State.view) {
    case "dashboard": return renderDashboardView();
    case "new-ticket": return renderNewTicketView();
    case "tickets": return renderTicketsView();
    case "issues": return renderIssuesView();
    case "customers": return renderCustomersView();
    case "staff": return renderStaffView();
    case "audit": return renderAuditView();
    default: return renderDashboardView();
  }
}

/* ---------------- Dashboard View ---------------- */
function renderDashboardView() {
  const m = State.metrics;
  if (!m) return `<div class="empty-state">Loading dashboard metrics…</div>`;
  const k = m.kpis;
  const outages = m.active_outages || [];
  const urgentTickets = State.tickets
    .filter((t) => t.status !== "Resolved" && (t.priority === "Critical" || t.priority === "High" || t.is_overdue))
    .slice(0, 6);

  return `
    ${outages.length ? `
      <div class="outage-banner">
        <div class="outage-banner-left">
          <div class="pulse-dot"></div>
          <div>
            <strong style="color:#991B1B;font-size:14px;">${outages.length} Active Outage / Issue Cluster${outages.length > 1 ? "s" : ""} Detected</strong>
            <div class="small" style="color:#7F1D1D;">
              ${esc(outages[0].group_code)} — ${esc(outages[0].title)} (${outages[0].open_ticket_count} open linked tickets)
            </div>
          </div>
        </div>
        <button class="btn btn-danger btn-sm" data-nav="issues">Investigate Outage</button>
      </div>
    ` : ""}

    <div class="kpi-grid">
      <div class="kpi-card" style="--accent:#1D4ED8;">
        <div class="kpi-label">Total Complaints</div>
        <div class="kpi-value">${k.total_tickets}</div>
        <div class="kpi-sub">${k.resolved_tickets} resolved • ${k.open_tickets + k.in_progress_tickets} active</div>
      </div>
      <div class="kpi-card" style="--accent:#7C3AED;">
        <div class="kpi-label">Open & In Progress</div>
        <div class="kpi-value">${k.open_tickets + k.in_progress_tickets}</div>
        <div class="kpi-sub">${k.open_tickets} open • ${k.in_progress_tickets} in progress</div>
      </div>
      <div class="kpi-card" style="--accent:#DC2626;">
        <div class="kpi-label">Critical / High Active</div>
        <div class="kpi-value" style="color:${k.critical_open > 0 ? "#DC2626" : "var(--navy)"};">${k.critical_open + k.high_open}</div>
        <div class="kpi-sub">${k.critical_open} critical • ${k.high_open} high</div>
      </div>
      <div class="kpi-card" style="--accent:#38BDF8;">
        <div class="kpi-label">Avg Resolution Time</div>
        <div class="kpi-value">${k.avg_resolution_hours}<span style="font-size:15px;font-weight:600;">h</span></div>
        <div class="kpi-sub">First response avg: ${k.avg_first_response_minutes}m</div>
      </div>
      <div class="kpi-card" style="--accent:#16A34A;">
        <div class="kpi-label">SLA Compliance</div>
        <div class="kpi-value" style="color:${k.sla_compliance_rate >= 85 ? "#16A34A" : "#D97706"};">${k.sla_compliance_rate}%</div>
        <div class="kpi-sub">${k.at_risk_tickets} at risk right now</div>
      </div>
      <div class="kpi-card" style="--accent:#EA580C;">
        <div class="kpi-label">Overdue / Escalated</div>
        <div class="kpi-value">${k.overdue_tickets}</div>
        <div class="kpi-sub">${k.escalated_open} escalated • ${k.duplicate_flagged} dup flags</div>
      </div>
    </div>

    <div class="grid-2-wide">
      <div class="card">
        <div class="card-header">
          <div>
            <h3>7-Day Complaint & Resolution Trend</h3>
            <p>Incoming multi-channel volume vs resolved tickets</p>
          </div>
          <span class="badge badge-cyan">${esc(m.system.database_type)}</span>
        </div>
        ${Charts.renderTrendChart(m.trend_7d)}
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h3>Category Distribution</h3>
            <p>Automated AI & rule-based classification</p>
          </div>
        </div>
        ${Charts.renderBars(m.distributions.by_category, (_item, idx) => ["#DC2626", "#1D4ED8", "#7C3AED", "#D97706", "#38BDF8", "#64748B"][idx % 6])}
      </div>
    </div>

    <div class="grid-3">
      <div class="card">
        <div class="card-header">
          <div>
            <h3>Priority Mix</h3>
            <p>All complaints by urgency level</p>
          </div>
        </div>
        ${Charts.renderDonut(m.distributions.by_priority, PRIORITY_COLORS, "Tickets")}
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h3>Status & Sentiment</h3>
            <p>Operational state and customer mood</p>
          </div>
        </div>
        ${Charts.renderDonut(m.distributions.by_status, STATUS_COLORS, "Status")}
        <div style="margin-top:14px;padding-top:12px;border-top:1px solid var(--border);display:flex;gap:8px;flex-wrap:wrap;">
          ${m.distributions.by_sentiment.map((s) => `${sentimentBadge(`${s.name}: ${s.count}`)}`).join("")}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <div>
            <h3>AI & Detection Telemetry</h3>
            <p>Triage engine & similarity metrics</p>
          </div>
        </div>
        <div class="metric-pair" style="margin-bottom:12px;">
          <div class="mini-stat">
            <span>Groq Analyzed</span>
            <strong style="color:var(--blue);">${m.ai_metrics.groq_analyzed}</strong>
          </div>
          <div class="mini-stat">
            <span>Rule Fallback</span>
            <strong>${m.ai_metrics.rule_fallback_analyzed}</strong>
          </div>
          <div class="mini-stat">
            <span>Avg Confidence</span>
            <strong>${Math.round((m.ai_metrics.avg_confidence || 0) * 100)}%</strong>
          </div>
          <div class="mini-stat">
            <span>Issue Clusters</span>
            <strong style="color:var(--high);">${m.ai_metrics.issue_groups_total}</strong>
          </div>
        </div>
        <div class="small muted">Top Affected Areas</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:6px;">
          ${(m.top_areas || []).map((a) => `<span class="entity-chip">${esc(a.area)}: <strong>${a.count}</strong></span>`).join("")}
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h3>Priority Action Queue</h3>
          <p>Active Critical, High-priority, and SLA-overdue tickets requiring immediate attention</p>
        </div>
        <button class="btn btn-secondary btn-sm" data-nav="tickets">View All Tickets</button>
      </div>
      ${urgentTickets.length ? `
        <div class="table-wrap" style="border:0;">
          <table>
            <thead>
              <tr>
                <th>Ticket ID</th>
                <th>Complaint & Customer</th>
                <th>Area</th>
                <th>Priority</th>
                <th>Status</th>
                <th>SLA</th>
                <th>Assignee</th>
              </tr>
            </thead>
            <tbody>
              ${urgentTickets.map((t) => `
                <tr class="clickable" data-open-ticket="${t.id}">
                  <td><strong class="mono">${esc(t.ticket_code)}</strong>${t.is_outage_suspected ? ` <span class="badge badge-critical" style="font-size:10px;">Outage</span>` : ""}</td>
                  <td>
                    <span class="ticket-subject">${esc(t.subject)}</span>
                    <span class="muted small">${esc(t.customer_name)} • ${esc(t.channel)}</span>
                  </td>
                  <td>${esc(t.area)}</td>
                  <td>${priorityBadge(t.priority)}</td>
                  <td>${statusBadge(t.status)}</td>
                  <td>${slaBadge(t.sla_status, t.is_overdue)}</td>
                  <td>${esc(t.assigned_to_name || "Unassigned")}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      ` : `<div class="empty-state">No urgent open tickets! Great job.</div>`}
    </div>
  `;
}

/* ---------------- New Complaint + Live AI Triage View ---------------- */
function renderNewTicketView() {
  const ai = State.aiPreview;
  return `
    <div class="sample-pills">
      <span class="muted small" style="align-self:center;font-weight:600;">Quick demo scenarios:</span>
      ${SAMPLE_COMPLAINTS.map((s, idx) => `<button type="button" class="sample-pill" data-sample="${idx}">${esc(s.label)}</button>`).join("")}
    </div>

    <div class="intake-layout">
      <div class="card">
        <div class="card-header">
          <div>
            <h3>Register Customer Complaint</h3>
            <p>Submit complaints from Phone, WhatsApp, Email, Walk-in, or Web</p>
          </div>
        </div>

        <form id="new-ticket-form">
          <div class="form-group">
            <label for="nt-customer">Existing Customer (or leave blank to register new below)</label>
            <select id="nt-customer" class="select">
              <option value="">— Create / Match by Name & Phone —</option>
              ${State.customers.map((c) => `<option value="${c.id}" data-area="${esc(c.area)}">${esc(c.full_name)} • ${esc(c.phone)} (${esc(c.area)})</option>`).join("")}
            </select>
          </div>

          <div class="form-grid-2" id="new-customer-fields">
            <div class="form-group">
              <label for="nt-cname">Customer Name</label>
              <input id="nt-cname" class="input" placeholder="e.g. Rohan Verma" />
            </div>
            <div class="form-group">
              <label for="nt-cphone">Customer Phone</label>
              <input id="nt-cphone" class="input" placeholder="+91-98201-55599" />
            </div>
          </div>

          <div class="form-grid-3">
            <div class="form-group">
              <label for="nt-channel">Channel</label>
              <select id="nt-channel" class="select">
                <option>Phone</option>
                <option>WhatsApp</option>
                <option>Email</option>
                <option>Walk-in</option>
                <option>Web</option>
              </select>
            </div>
            <div class="form-group">
              <label for="nt-area">Service Area</label>
              <input id="nt-area" class="input" value="Sector 14" placeholder="Sector 14" required />
            </div>
            <div class="form-group">
              <label for="nt-cemail">Email (optional)</label>
              <input id="nt-cemail" class="input" type="email" placeholder="customer@example.com" />
            </div>
          </div>

          <div class="form-group">
            <label for="nt-subject">Complaint Subject</label>
            <input id="nt-subject" class="input" placeholder="Short summary of the complaint" required />
          </div>

          <div class="form-group">
            <label for="nt-description">Complaint Details</label>
            <textarea id="nt-description" class="textarea" rows="5" placeholder="Paste WhatsApp message, email body, or phone call notes here…" required></textarea>
          </div>

          <div class="form-grid-3" style="padding-top:8px;border-top:1px solid var(--border);margin-top:8px;">
            <div class="form-group">
              <label for="nt-cat-override">Category Override (optional)</label>
              <select id="nt-cat-override" class="select">
                <option value="">Auto-detect (AI)</option>
                <option>Service Outage</option>
                <option>Technical</option>
                <option>Billing</option>
                <option>Installation</option>
                <option>Account</option>
                <option>General</option>
              </select>
            </div>
            <div class="form-group">
              <label for="nt-prio-override">Priority Override (optional)</label>
              <select id="nt-prio-override" class="select">
                <option value="">Auto-detect (AI)</option>
                <option>Critical</option>
                <option>High</option>
                <option>Medium</option>
                <option>Low</option>
              </select>
            </div>
            <div class="form-group">
              <label for="nt-assignee">Assignee (optional)</label>
              <select id="nt-assignee" class="select">
                <option value="">Auto-assign by category</option>
                ${State.users.filter((u) => u.is_active).map((u) => `<option value="${u.id}">${esc(u.full_name)} (${esc(u.department)})</option>`).join("")}
              </select>
            </div>
          </div>

          <div style="display:flex;gap:10px;justify-content:flex-end;margin-top:8px;">
            <button type="button" class="btn btn-cyan" id="run-ai-preview">${ICONS.spark} Preview AI Analysis</button>
            <button type="submit" class="btn btn-primary" id="submit-ticket-btn">Create Smart Ticket</button>
          </div>
        </form>
      </div>

      <div class="ai-panel">
        <div class="card-header" style="margin-bottom:10px;">
          <div>
            <h3>${ICONS.spark} Live AI Triage Preview</h3>
            <p>Inspect classification, entities, reply draft & similar tickets</p>
          </div>
          ${ai ? `<span class="badge ${ai.analysis_source === "groq" ? "badge-cyan" : "badge-neutral"}">${ai.analysis_source === "groq" ? "Groq LLM" : "Rule Fallback"}</span>` : ""}
        </div>

        ${!ai ? `
          <div class="empty-state" style="padding:36px 14px;">
            <div style="color:#0284c7;margin-bottom:8px;">${ICONS.spark}</div>
            <strong style="color:var(--navy);">Ready to analyze</strong>
            <p class="small muted" style="margin:6px 0 0;">Enter complaint details or pick a demo scenario above, then click <strong>Preview AI Analysis</strong>.</p>
          </div>
        ` : `
          <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:12px;">
            <span class="badge badge-open">${esc(ai.category)}</span>
            ${priorityBadge(ai.priority)}
            ${sentimentBadge(ai.sentiment)}
            ${ai.is_outage_suspected ? `<span class="badge badge-critical">Possible Outage</span>` : ""}
            <span class="badge badge-neutral">Conf: ${Math.round(ai.confidence * 100)}%</span>
          </div>

          <div class="ai-box">
            <div class="small muted" style="font-weight:700;margin-bottom:4px;">SUMMARY</div>
            <div style="font-size:13px;color:var(--navy);">${esc(ai.summary)}</div>
          </div>

          <div style="margin-bottom:12px;">
            <div class="small muted" style="font-weight:700;margin-bottom:5px;">EXTRACTED INFORMATION</div>
            ${Object.entries(ai.extracted_entities || {}).map(([key, val]) => {
              if (val === null || val === undefined || (Array.isArray(val) && !val.length)) return "";
              const display = Array.isArray(val) ? val.join(", ") : String(val);
              return `<span class="entity-chip"><strong>${esc(key.replace(/_/g, " "))}:</strong> ${esc(display)}</span>`;
            }).join("")}
          </div>

          <div class="ai-box" style="background:#fff;border-color:var(--border);">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px;">
              <span class="small muted" style="font-weight:700;">SUGGESTED SUPPORT RESPONSE</span>
              <button type="button" class="btn btn-ghost btn-sm" id="copy-preview-reply">${ICONS.copy} Copy</button>
            </div>
            <div style="font-size:12.5px;color:var(--text-secondary);line-height:1.5;">${esc(ai.suggested_response)}</div>
          </div>

          <div>
            <div style="display:flex;justify-content:space-between;align-items:center;">
              <span class="small muted" style="font-weight:700;">SIMILAR / DUPLICATE TICKETS (${ai.similar_tickets.length})</span>
              <span class="small muted">${esc(ai.embedding_engine)}</span>
            </div>
            ${ai.similar_tickets.length ? ai.similar_tickets.map((s) => `
              <div class="similar-card ${s.is_duplicate_candidate ? "dup" : ""}">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
                  <strong class="mono">${esc(s.ticket_code)}</strong>
                  <span class="badge ${s.is_duplicate_candidate ? "badge-critical" : "badge-medium"}">${Math.round(s.similarity_score * 100)}% match</span>
                </div>
                <div style="font-size:12.5px;font-weight:600;margin-top:3px;">${esc(s.subject)}</div>
                <div class="small muted">${esc(s.area)} • ${esc(s.status)} ${s.same_area ? "• Same area" : ""}</div>
              </div>
            `).join("") : `<p class="small muted" style="margin:6px 0 0;">No similar recent complaints found.</p>`}
          </div>
          ${ai.fallback_reason ? `<p class="small muted" style="margin:12px 0 0;">Note: ${esc(ai.fallback_reason)}</p>` : ""}
        `}
      </div>
    </div>
  `;
}

/* ---------------- Tickets List View ---------------- */
function renderTicketsView() {
  const f = State.ticketFilters;
  return `
    <div class="card">
      <div class="toolbar">
        <div class="search-box">
          ${ICONS.search}
          <input id="tf-search" class="input" placeholder="Search ticket ID, subject, area…" value="${esc(f.search)}" />
        </div>
        <select id="tf-status" class="select">
          ${["All", "Open", "In Progress", "Resolved"].map((o) => `<option ${f.status === o ? "selected" : ""}>${o}</option>`).join("")}
        </select>
        <select id="tf-priority" class="select">
          ${["All", "Critical", "High", "Medium", "Low"].map((o) => `<option ${f.priority === o ? "selected" : ""}>${o}</option>`).join("")}
        </select>
        <select id="tf-category" class="select">
          ${["All", "Service Outage", "Technical", "Billing", "Installation", "Account", "General"].map((o) => `<option ${f.category === o ? "selected" : ""}>${o}</option>`).join("")}
        </select>
        <label class="small" style="display:flex;align-items:center;gap:5px;cursor:pointer;font-weight:600;color:var(--text-secondary);">
          <input type="checkbox" id="tf-overdue" ${f.overdue_only ? "checked" : ""} /> Overdue
        </label>
        <label class="small" style="display:flex;align-items:center;gap:5px;cursor:pointer;font-weight:600;color:var(--text-secondary);">
          <input type="checkbox" id="tf-outage" ${f.outage_only ? "checked" : ""} /> Outages
        </label>
        <button class="btn btn-secondary btn-sm" id="tf-apply">Apply</button>
      </div>

      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Ticket</th>
              <th>Complaint & Customer</th>
              <th>Category</th>
              <th>Priority</th>
              <th>Sentiment</th>
              <th>Status</th>
              <th>SLA</th>
              <th>Assignee</th>
              <th>Created</th>
            </tr>
          </thead>
          <tbody>
            ${State.tickets.length ? State.tickets.map((t) => `
              <tr class="clickable" data-open-ticket="${t.id}">
                <td>
                  <strong class="mono">${esc(t.ticket_code)}</strong>
                  <div style="margin-top:3px;display:flex;gap:3px;flex-wrap:wrap;">
                    ${t.issue_group_code ? `<span class="badge badge-high" style="font-size:10px;padding:1px 6px;">${esc(t.issue_group_code)}</span>` : ""}
                    ${t.is_escalated ? `<span class="badge badge-critical" style="font-size:10px;padding:1px 6px;">Escalated</span>` : ""}
                  </div>
                </td>
                <td>
                  <span class="ticket-subject">${esc(t.subject)}</span>
                  <span class="muted small">${esc(t.customer_name)} • ${esc(t.area)} • ${esc(t.channel)}</span>
                </td>
                <td><span class="badge badge-neutral">${esc(t.category)}</span></td>
                <td>${priorityBadge(t.priority)}</td>
                <td>${sentimentBadge(t.sentiment)}</td>
                <td>${statusBadge(t.status)}</td>
                <td>${slaBadge(t.sla_status, t.is_overdue)}</td>
                <td class="small">${esc(t.assigned_to_name || "Unassigned")}</td>
                <td class="small muted" style="white-space:nowrap;">${relTime(t.created_at)}</td>
              </tr>
            `).join("") : `<tr><td colspan="9"><div class="empty-state">No tickets match the current filters.</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

/* ---------------- Issue Groups / Outages View ---------------- */
function renderIssuesView() {
  return `
    ${State.issues.length ? `
      <div class="issue-grid">
        ${State.issues.map((g) => `
          <div class="issue-card ${g.suspected_outage && g.status !== "Resolved" ? "outage" : ""}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:8px;">
              <div>
                <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px;">
                  <strong class="mono" style="color:var(--navy);">${esc(g.group_code)}</strong>
                  ${priorityBadge(g.severity)}
                  <span class="badge ${g.status === "Resolved" ? "badge-resolved" : g.status === "Confirmed Outage" ? "badge-critical" : "badge-high"}">${esc(g.status)}</span>
                </div>
                <h3 style="margin:0;font-size:16px;color:var(--navy);">${esc(g.title)}</h3>
              </div>
              <div style="text-align:right;">
                <strong style="font-size:22px;color:var(--navy);">${g.ticket_count}</strong>
                <div class="small muted">${g.open_ticket_count} open</div>
              </div>
            </div>
            <p class="small" style="color:var(--text-secondary);margin:0 0 12px;">${esc(g.summary || "")}</p>
            <div class="small muted" style="margin-bottom:10px;">Area: <strong>${esc(g.area || "Multiple")}</strong> • Category: <strong>${esc(g.category)}</strong> • Updated ${relTime(g.updated_at)}</div>

            <div class="table-wrap" style="margin-bottom:12px;">
              <table>
                <tbody>
                  ${g.tickets.map((t) => `
                    <tr class="clickable" data-open-ticket="${t.id}">
                      <td><strong class="mono">${esc(t.ticket_code)}</strong></td>
                      <td class="small" style="max-width:220px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;">${esc(t.subject)}</td>
                      <td>${statusBadge(t.status)}</td>
                      ${canManage() ? `<td style="text-align:right;"><button class="btn btn-ghost btn-sm" data-unlink-group="${g.id}" data-unlink-ticket="${t.id}" title="Unlink">Unlink</button></td>` : ""}
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>

            ${canManage() && g.status !== "Resolved" ? `
              <div style="display:flex;gap:8px;justify-content:flex-end;">
                ${g.status !== "Confirmed Outage" ? `<button class="btn btn-danger btn-sm" data-issue-confirm="${g.id}">Confirm Outage</button>` : ""}
                <button class="btn btn-success btn-sm" data-issue-resolve="${g.id}">Resolve Group & All Linked Tickets</button>
              </div>
            ` : ""}
          </div>
        `).join("")}
      </div>
    ` : `<div class="card"><div class="empty-state">No related issue groups or outages detected yet.</div></div>`}
  `;
}

/* ---------------- Customers View ---------------- */
function renderCustomersView() {
  return `
    <div class="card">
      <div class="toolbar">
        <div class="search-box">
          ${ICONS.search}
          <input id="cust-search" class="input" placeholder="Search customer name, phone, account number, area…" />
        </div>
        <button class="btn btn-primary btn-sm" id="add-customer-btn">${ICONS.plus} Add Customer</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Account #</th>
              <th>Customer Name</th>
              <th>Contact</th>
              <th>Service Area</th>
              <th>Plan</th>
              <th>Total Tickets</th>
              <th>Open</th>
            </tr>
          </thead>
          <tbody>
            ${State.customers.map((c) => `
              <tr class="clickable" data-open-customer="${c.id}">
                <td class="mono small">${esc(c.account_number || "—")}</td>
                <td><strong>${esc(c.full_name)}</strong></td>
                <td class="small">${esc(c.phone)}<div class="muted">${esc(c.email || "")}</div></td>
                <td>${esc(c.area)}</td>
                <td class="small">${esc(c.plan_name || "Standard")}</td>
                <td><strong>${c.ticket_count}</strong></td>
                <td>${c.open_ticket_count > 0 ? `<span class="badge badge-high">${c.open_ticket_count}</span>` : `<span class="badge badge-resolved">0</span>`}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

/* ---------------- Staff & Roles View ---------------- */
function renderStaffView() {
  return `
    <div class="card">
      <div class="card-header">
        <div>
          <h3>Support Team & Role-Based Access</h3>
          <p>Auto-assignment routes tickets based on department workload</p>
        </div>
        ${isAdmin() ? `<button class="btn btn-primary btn-sm" id="add-staff-btn">${ICONS.plus} Add Staff Member</button>` : ""}
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Staff Member</th>
              <th>Email</th>
              <th>Role</th>
              <th>Department</th>
              <th>Status</th>
              ${isAdmin() ? `<th>Action</th>` : ""}
            </tr>
          </thead>
          <tbody>
            ${State.users.map((u) => `
              <tr>
                <td>
                  <div style="display:flex;align-items:center;gap:9px;">
                    <div class="avatar" style="width:30px;height:30px;font-size:11px;">${initials(u.full_name)}</div>
                    <strong>${esc(u.full_name)}</strong>
                  </div>
                </td>
                <td class="small">${esc(u.email)}</td>
                <td><span class="badge ${u.role === "admin" ? "badge-critical" : u.role === "manager" ? "badge-cyan" : "badge-neutral"}" style="text-transform:capitalize;">${esc(u.role)}</span></td>
                <td>${esc(u.department)}</td>
                <td>${u.is_active ? `<span class="badge badge-resolved">Active</span>` : `<span class="badge badge-neutral">Inactive</span>`}</td>
                ${isAdmin() ? `<td>${u.id !== State.user.id ? `<button class="btn btn-secondary btn-sm" data-toggle-user="${u.id}" data-active="${u.is_active}">${u.is_active ? "Deactivate" : "Activate"}</button>` : `<span class="small muted">You</span>`}</td>` : ""}
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

/* ---------------- Audit Logs View ---------------- */
function renderAuditView() {
  return `
    <div class="card">
      <div class="toolbar">
        <strong style="margin-right:auto;color:var(--navy);">System Activity & Audit History</strong>
        <select id="audit-filter" class="select">
          ${["All", "created", "ai_analysis", "assigned", "grouped", "escalated", "sla_breach", "updated", "comment", "bulk_resolved"].map((a) => `<option>${a}</option>`).join("")}
        </select>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Timestamp</th>
              <th>Ticket</th>
              <th>Actor</th>
              <th>Event</th>
              <th>Description</th>
            </tr>
          </thead>
          <tbody>
            ${State.auditLogs.length ? State.auditLogs.map((a) => `
              <tr class="clickable" data-open-ticket="${a.ticket_id}">
                <td class="small muted" style="white-space:nowrap;">${fmtDate(a.created_at)}</td>
                <td class="mono"><strong>${esc(a.ticket_code || `#${a.ticket_id}`)}</strong></td>
                <td class="small">${esc(a.actor_name)}</td>
                <td><span class="badge badge-neutral">${esc(a.action_type)}</span></td>
                <td class="small">${esc(a.description)}</td>
              </tr>
            `).join("") : `<tr><td colspan="5"><div class="empty-state">No audit logs found.</div></td></tr>`}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

/* ---------------- Modals & Ticket Drawer ---------------- */
function renderModalLayer() {
  if (!State.modal) return "";
  if (State.modal === "ticket-drawer" && State.activeTicket) {
    return renderTicketDrawer(State.activeTicket);
  }
  if (State.modal === "customer-detail" && State.activeCustomer) {
    return renderCustomerDetailModal(State.activeCustomer);
  }
  if (State.modal === "add-customer") return renderAddCustomerModal();
  if (State.modal === "add-staff") return renderAddStaffModal();
  return "";
}

function renderTicketDrawer(t) {
  const sla = t.sla_record;
  return `
    <div class="modal-backdrop drawer-mode" id="modal-backdrop">
      <div class="drawer" role="dialog">
        <div class="modal-header">
          <div>
            <div style="display:flex;align-items:center;gap:8px;">
              <strong class="mono" style="font-size:16px;color:var(--navy);">${esc(t.ticket_code)}</strong>
              ${priorityBadge(t.priority)}
              ${statusBadge(t.status)}
              ${t.is_outage_suspected ? `<span class="badge badge-critical">Possible Outage</span>` : ""}
              ${t.is_escalated ? `<span class="badge badge-high">Escalated</span>` : ""}
            </div>
            <div class="small muted" style="margin-top:3px;">${esc(t.customer.full_name)} • ${esc(t.area)} • ${esc(t.channel)} • Created ${fmtDate(t.created_at)}</div>
          </div>
          <button class="icon-btn" id="close-modal">${ICONS.close}</button>
        </div>

        <div class="modal-body">
          <h2 style="margin:0 0 8px;font-size:19px;color:var(--navy);">${esc(t.subject)}</h2>
          <p style="margin:0 0 18px;color:var(--text-secondary);background:#f8fafc;border:1px solid var(--border);padding:12px 14px;border-radius:10px;white-space:pre-wrap;">${esc(t.description)}</p>

          <div class="drawer-grid">
            <div>
              <div class="ai-box">
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
                  <strong style="font-size:13px;color:var(--navy);">${ICONS.spark} AI Complaint Analysis</strong>
                  <span class="badge ${t.analysis_source === "groq" ? "badge-cyan" : "badge-neutral"}">${t.analysis_source === "groq" ? "Groq LLM" : "Rule Fallback"} • ${Math.round(t.analysis_confidence * 100)}%</span>
                </div>
                <div class="small" style="color:var(--text-secondary);margin-bottom:8px;">${esc(t.summary || "")}</div>
                <div style="margin-bottom:10px;">
                  ${Object.entries(t.extracted_entities || {}).map(([k, v]) => {
                    if (v === null || v === undefined || (Array.isArray(v) && !v.length)) return "";
                    return `<span class="entity-chip"><strong>${esc(k.replace(/_/g, " "))}:</strong> ${esc(Array.isArray(v) ? v.join(", ") : String(v))}</span>`;
                  }).join("")}
                </div>
                ${t.suggested_response ? `
                  <div style="background:#fff;border:1px solid var(--border);border-radius:8px;padding:10px;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
                      <span class="small muted" style="font-weight:700;">SUGGESTED REPLY</span>
                      <div style="display:flex;gap:4px;">
                        <button class="btn btn-ghost btn-sm" id="use-suggested-reply">Use Reply</button>
                        <button class="btn btn-ghost btn-sm" id="copy-suggested-reply">${ICONS.copy}</button>
                      </div>
                    </div>
                    <div class="small" style="color:var(--text-secondary);">${esc(t.suggested_response)}</div>
                  </div>
                ` : ""}
              </div>

              ${t.related_tickets && t.related_tickets.length ? `
                <div class="card" style="padding:14px;margin-bottom:14px;">
                  <strong style="font-size:13px;color:var(--navy);">Similar / Related Tickets (${t.related_tickets.length})</strong>
                  ${t.related_tickets.map((r) => `
                    <div class="similar-card ${r.is_duplicate_candidate ? "dup" : ""}" style="cursor:pointer;" data-open-ticket="${r.ticket_id}">
                      <div style="display:flex;justify-content:space-between;">
                        <strong class="mono small">${esc(r.ticket_code)}</strong>
                        <span class="badge ${r.is_duplicate_candidate ? "badge-critical" : "badge-medium"}">${Math.round(r.similarity_score * 100)}%</span>
                      </div>
                      <div class="small" style="font-weight:600;">${esc(r.subject)}</div>
                      <div class="small muted">${esc(r.area)} • ${esc(r.status)}</div>
                    </div>
                  `).join("")}
                </div>
              ` : ""}

              <div class="card" style="padding:14px;">
                <strong style="font-size:13px;color:var(--navy);display:block;margin-bottom:10px;">Add Internal Note / Customer Reply</strong>
                <textarea id="comment-input" class="textarea" rows="3" placeholder="Write update or response to customer…"></textarea>
                <div style="display:flex;justify-content:flex-end;margin-top:8px;">
                  <button class="btn btn-primary btn-sm" id="post-comment-btn">Post Update</button>
                </div>
              </div>
            </div>

            <div>
              <div class="card" style="padding:14px;margin-bottom:14px;">
                <strong style="font-size:13px;color:var(--navy);display:block;margin-bottom:10px;">Workflow Controls</strong>
                <div class="form-group">
                  <label>Status</label>
                  <select id="td-status" class="select">
                    ${["Open", "In Progress", "Resolved"].map((s) => `<option ${t.status === s ? "selected" : ""}>${s}</option>`).join("")}
                  </select>
                </div>
                <div class="form-group">
                  <label>Priority</label>
                  <select id="td-priority" class="select">
                    ${["Critical", "High", "Medium", "Low"].map((p) => `<option ${t.priority === p ? "selected" : ""}>${p}</option>`).join("")}
                  </select>
                </div>
                <div class="form-group">
                  <label>Assigned Agent</label>
                  <select id="td-assignee" class="select">
                    ${State.users.filter((u) => u.is_active).map((u) => `<option value="${u.id}" ${t.assigned_to_id === u.id ? "selected" : ""}>${esc(u.full_name)} (${esc(u.department)})</option>`).join("")}
                  </select>
                </div>
                <div class="form-group">
                  <label>Resolution Notes</label>
                  <textarea id="td-notes" class="textarea" rows="2" placeholder="Root cause / resolution summary">${esc(t.resolution_notes || "")}</textarea>
                </div>
                <div style="display:flex;gap:8px;">
                  <button class="btn btn-primary btn-sm" style="flex:1;" id="save-ticket-btn">Save Changes</button>
                  <button class="btn ${t.is_escalated ? "btn-secondary" : "btn-danger"} btn-sm" id="toggle-escalate-btn">${t.is_escalated ? "Clear Escalation" : "Escalate"}</button>
                </div>
              </div>

              ${sla ? `
                <div class="card" style="padding:14px;margin-bottom:14px;">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
                    <strong style="font-size:13px;color:var(--navy);">SLA Tracking</strong>
                    ${slaBadge(sla.status, sla.is_overdue)}
                  </div>
                  <div class="small muted" style="margin-bottom:4px;">Policy: <strong>${esc(sla.policy_name)}</strong></div>
                  <div class="small">First response due: <strong>${fmtDate(sla.first_response_due_at)}</strong></div>
                  <div class="small">Resolution due: <strong>${fmtDate(sla.resolution_due_at)}</strong></div>
                  ${t.status !== "Resolved" ? `<div class="small" style="margin-top:4px;color:${sla.minutes_remaining < 0 ? "var(--critical)" : "var(--blue)"};font-weight:700;">${sla.minutes_remaining < 0 ? `${Math.abs(sla.minutes_remaining)} min overdue` : `${sla.minutes_remaining} min remaining`}</div>` : ""}
                </div>
              ` : ""}

              <div class="card" style="padding:14px;">
                <strong style="font-size:13px;color:var(--navy);display:block;margin-bottom:10px;">Activity Timeline</strong>
                <div class="timeline" style="max-height:280px;overflow-y:auto;">
                  ${(t.activities || []).map((a) => `
                    <div class="timeline-item">
                      <div class="timeline-dot ${esc(a.action_type === "ai_analysis" ? "ai" : a.action_type)}"></div>
                      <div class="timeline-content">
                        <div style="display:flex;justify-content:space-between;gap:6px;">
                          <strong class="small">${esc(a.actor_name)}</strong>
                          <span class="muted" style="font-size:10.5px;">${relTime(a.created_at)}</span>
                        </div>
                        <div class="small" style="color:var(--text-secondary);margin-top:2px;">${esc(a.description)}</div>
                      </div>
                    </div>
                  `).join("")}
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderCustomerDetailModal(data) {
  const c = data.customer;
  return `
    <div class="modal-backdrop" id="modal-backdrop">
      <div class="modal" style="max-width:680px;">
        <div class="modal-header">
          <div>
            <h3 style="margin:0;">${esc(c.full_name)}</h3>
            <div class="small muted">${esc(c.account_number || "")} • ${esc(c.area)} • ${esc(c.plan_name || "Standard")}</div>
          </div>
          <button class="icon-btn" id="close-modal">${ICONS.close}</button>
        </div>
        <div class="modal-body">
          <div class="metric-pair" style="margin-bottom:14px;">
            <div class="mini-stat"><span>Phone</span><strong style="font-size:14px;">${esc(c.phone)}</strong></div>
            <div class="mini-stat"><span>Email</span><strong style="font-size:14px;">${esc(c.email || "—")}</strong></div>
          </div>
          <strong class="small muted" style="display:block;margin-bottom:8px;">COMPLAINT HISTORY (${data.tickets.length})</strong>
          <div class="table-wrap">
            <table>
              <tbody>
                ${data.tickets.length ? data.tickets.map((t) => `
                  <tr class="clickable" data-open-ticket="${t.id}">
                    <td class="mono"><strong>${esc(t.ticket_code)}</strong></td>
                    <td class="small">${esc(t.subject)}</td>
                    <td>${priorityBadge(t.priority)}</td>
                    <td>${statusBadge(t.status)}</td>
                  </tr>
                `).join("") : `<tr><td class="empty-state">No complaints yet.</td></tr>`}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  `;
}

function renderAddCustomerModal() {
  return `
    <div class="modal-backdrop" id="modal-backdrop">
      <div class="modal">
        <div class="modal-header">
          <h3 style="margin:0;">Add New Customer</h3>
          <button class="icon-btn" id="close-modal">${ICONS.close}</button>
        </div>
        <div class="modal-body">
          <form id="add-customer-form">
            <div class="form-group"><label>Full Name</label><input id="mc-name" class="input" required /></div>
            <div class="form-grid-2">
              <div class="form-group"><label>Phone</label><input id="mc-phone" class="input" required /></div>
              <div class="form-group"><label>Email</label><input id="mc-email" class="input" type="email" /></div>
            </div>
            <div class="form-grid-2">
              <div class="form-group"><label>Service Area</label><input id="mc-area" class="input" value="Central Zone" required /></div>
              <div class="form-group"><label>Plan Name</label><input id="mc-plan" class="input" value="Fiber Home 100" /></div>
            </div>
            <div class="form-group"><label>Address</label><input id="mc-address" class="input" /></div>
            <div style="display:flex;justify-content:flex-end;gap:8px;">
              <button type="button" class="btn btn-secondary" id="close-modal-2">Cancel</button>
              <button type="submit" class="btn btn-primary">Save Customer</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  `;
}

function renderAddStaffModal() {
  return `
    <div class="modal-backdrop" id="modal-backdrop">
      <div class="modal">
        <div class="modal-header">
          <h3 style="margin:0;">Add Staff Member</h3>
          <button class="icon-btn" id="close-modal">${ICONS.close}</button>
        </div>
        <div class="modal-body">
          <form id="add-staff-form">
            <div class="form-group"><label>Full Name</label><input id="ms-name" class="input" required /></div>
            <div class="form-group"><label>Email</label><input id="ms-email" class="input" type="email" required /></div>
            <div class="form-group"><label>Temporary Password</label><input id="ms-pass" class="input" type="password" minlength="6" required /></div>
            <div class="form-grid-2">
              <div class="form-group">
                <label>Role</label>
                <select id="ms-role" class="select"><option value="staff">Staff</option><option value="manager">Manager</option><option value="admin">Admin</option></select>
              </div>
              <div class="form-group">
                <label>Department</label>
                <select id="ms-dept" class="select">
                  <option>Network Operations</option>
                  <option>Technical Support</option>
                  <option>Billing & Accounts</option>
                  <option>Field Operations</option>
                  <option>General Support</option>
                </select>
              </div>
            </div>
            <div style="display:flex;justify-content:flex-end;gap:8px;">
              <button type="button" class="btn btn-secondary" id="close-modal-2">Cancel</button>
              <button type="submit" class="btn btn-primary">Create Staff Account</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  `;
}

/* ---------------- Event Binding ---------------- */
function bindAuthEvents() {
  document.querySelectorAll("[data-auth-tab]").forEach((btn) => {
    btn.addEventListener("click", () => {
      State.authTab = btn.dataset.authTab;
      State.trackError = null;
      render();
    });
  });

  document.querySelectorAll("[data-demo-email]").forEach((chip) => {
    chip.addEventListener("click", () => {
      document.getElementById("login-email").value = chip.dataset.demoEmail;
      document.getElementById("login-password").value = chip.dataset.demoPass;
    });
  });

  const loginForm = document.getElementById("login-form");
  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const errEl = document.getElementById("login-error");
      errEl.classList.add("hidden");
      try {
        const res = await API.login(
          document.getElementById("login-email").value.trim(),
          document.getElementById("login-password").value
        );
        API.setToken(res.access_token);
        State.user = res.user;
        State.view = "dashboard";
        await loadCoreData();
        toast(`Welcome back, ${res.user.full_name}!`, "success");
        render();
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("hidden");
      }
    });
  }

  const trackForm = document.getElementById("public-track-form");
  if (trackForm) {
    trackForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      State.trackError = null;
      State.trackResult = null;
      try {
        State.trackResult = await API.publicTrack(
          document.getElementById("track-code").value.trim(),
          document.getElementById("track-phone").value.trim()
        );
      } catch (err) {
        State.trackError = err.message;
      }
      render();
    });
  }
}

function bindShellEvents() {
  document.querySelectorAll("[data-nav]").forEach((btn) => {
    btn.addEventListener("click", () => navigate(btn.dataset.nav));
  });

  const logoutBtn = document.getElementById("logout-btn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      API.setToken(null);
      State.user = null;
      State.modal = null;
      render();
    });
  }

  const notifToggle = document.getElementById("notif-toggle");
  if (notifToggle) {
    notifToggle.addEventListener("click", async () => {
      State.notifOpen = !State.notifOpen;
      if (State.notifOpen) State.notifications = await API.notifications();
      render();
    });
  }

  const readAllBtn = document.getElementById("notif-read-all");
  if (readAllBtn) {
    readAllBtn.addEventListener("click", async () => {
      await API.markAllNotificationsRead();
      State.notifications = await API.notifications();
      render();
    });
  }

  document.querySelectorAll("[data-notif-id]").forEach((el) => {
    el.addEventListener("click", async () => {
      const id = el.dataset.notifId;
      const ticketId = el.dataset.notifTicket;
      await API.markNotificationRead(id);
      State.notifications = await API.notifications();
      if (ticketId) openTicket(Number(ticketId));
      else render();
    });
  });

  const sweepBtn = document.getElementById("sla-sweep-btn");
  if (sweepBtn) {
    sweepBtn.addEventListener("click", async () => {
      const res = await API.slaSweep();
      toast(`SLA sweep done: ${res.checked_tickets} checked, ${res.newly_breached} breached, ${res.newly_escalated} escalated`, "success");
      await loadCoreData();
      render();
    });
  }

  const backdrop = document.getElementById("modal-backdrop");
  if (backdrop) {
    backdrop.addEventListener("click", (e) => {
      if (e.target === backdrop) { State.modal = null; render(); }
    });
  }
  ["close-modal", "close-modal-2"].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener("click", () => { State.modal = null; render(); });
  });

  document.querySelectorAll("[data-open-ticket]").forEach((row) => {
    row.addEventListener("click", (e) => {
      if (e.target.closest("[data-unlink-ticket]")) return;
      openTicket(Number(row.dataset.openTicket));
    });
  });
}

function bindViewEvents() {
  // New Ticket & AI Preview
  document.querySelectorAll("[data-sample]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const s = SAMPLE_COMPLAINTS[Number(btn.dataset.sample)];
      document.getElementById("nt-channel").value = s.channel;
      document.getElementById("nt-area").value = s.area;
      document.getElementById("nt-subject").value = s.subject;
      document.getElementById("nt-description").value = s.description;
      document.getElementById("nt-cname").value = "Demo Subscriber";
      document.getElementById("nt-cphone").value = "+91-98000-11223";
    });
  });

  const custSelect = document.getElementById("nt-customer");
  if (custSelect) {
    custSelect.addEventListener("change", () => {
      const opt = custSelect.options[custSelect.selectedIndex];
      const fields = document.getElementById("new-customer-fields");
      if (custSelect.value) {
        fields.classList.add("hidden");
        if (opt.dataset.area) document.getElementById("nt-area").value = opt.dataset.area;
      } else {
        fields.classList.remove("hidden");
      }
    });
  }

  const previewBtn = document.getElementById("run-ai-preview");
  if (previewBtn) {
    previewBtn.addEventListener("click", async () => {
      const subject = document.getElementById("nt-subject").value.trim();
      const description = document.getElementById("nt-description").value.trim();
      if (description.length < 5) {
        toast("Enter at least a short complaint description first.", "error");
        return;
      }
      const saved = {
        customer: document.getElementById("nt-customer").value,
        cname: document.getElementById("nt-cname").value,
        cphone: document.getElementById("nt-cphone").value,
        cemail: document.getElementById("nt-cemail").value,
        channel: document.getElementById("nt-channel").value,
        area: document.getElementById("nt-area").value,
        subject,
        description,
      };
      previewBtn.disabled = true;
      previewBtn.textContent = "Analyzing…";
      try {
        State.aiPreview = await API.analyzePreview({
          subject,
          description,
          area: saved.area,
          channel: saved.channel,
        });
        render();
        document.getElementById("nt-customer").value = saved.customer;
        document.getElementById("nt-cname").value = saved.cname;
        document.getElementById("nt-cphone").value = saved.cphone;
        document.getElementById("nt-cemail").value = saved.cemail;
        document.getElementById("nt-channel").value = saved.channel;
        document.getElementById("nt-area").value = saved.area;
        document.getElementById("nt-subject").value = saved.subject;
        document.getElementById("nt-description").value = saved.description;
        if (saved.customer) document.getElementById("new-customer-fields").classList.add("hidden");
        toast("AI triage preview ready!", "success");
      } catch (err) {
        toast(err.message, "error");
        previewBtn.disabled = false;
        previewBtn.innerHTML = `${ICONS.spark} Preview AI Analysis`;
      }
    });
  }

  const copyPreview = document.getElementById("copy-preview-reply");
  if (copyPreview && State.aiPreview) {
    copyPreview.addEventListener("click", () => {
      navigator.clipboard?.writeText(State.aiPreview.suggested_response || "");
      toast("Suggested reply copied to clipboard", "success");
    });
  }

  const newTicketForm = document.getElementById("new-ticket-form");
  if (newTicketForm) {
    newTicketForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const btn = document.getElementById("submit-ticket-btn");
      btn.disabled = true;
      try {
        const custId = document.getElementById("nt-customer").value;
        const payload = {
          customer_id: custId ? Number(custId) : null,
          customer_name: custId ? null : document.getElementById("nt-cname").value.trim(),
          customer_phone: custId ? null : document.getElementById("nt-cphone").value.trim(),
          customer_email: document.getElementById("nt-cemail").value.trim() || null,
          channel: document.getElementById("nt-channel").value,
          area: document.getElementById("nt-area").value.trim(),
          subject: document.getElementById("nt-subject").value.trim(),
          description: document.getElementById("nt-description").value.trim(),
          category_override: document.getElementById("nt-cat-override").value || null,
          priority_override: document.getElementById("nt-prio-override").value || null,
          assigned_to_id: document.getElementById("nt-assignee").value ? Number(document.getElementById("nt-assignee").value) : null,
        };
        const created = await API.createTicket(payload);
        State.aiPreview = null;
        await loadCoreData();
        State.activeTicket = created;
        State.modal = "ticket-drawer";
        State.view = "tickets";
        toast(`Ticket ${created.ticket_code} created & triaged!`, "success");
        render();
      } catch (err) {
        toast(err.message, "error");
        btn.disabled = false;
      }
    });
  }

  // Ticket Filters
  const applyFilters = document.getElementById("tf-apply");
  if (applyFilters) {
    const run = async () => {
      State.ticketFilters = {
        search: document.getElementById("tf-search").value.trim(),
        status: document.getElementById("tf-status").value,
        priority: document.getElementById("tf-priority").value,
        category: document.getElementById("tf-category").value,
        overdue_only: document.getElementById("tf-overdue").checked,
        outage_only: document.getElementById("tf-outage").checked,
      };
      State.tickets = await API.tickets(State.ticketFilters);
      render();
    };
    applyFilters.addEventListener("click", run);
    document.getElementById("tf-search").addEventListener("keydown", (e) => { if (e.key === "Enter") run(); });
  }

  // Issue Groups
  document.querySelectorAll("[data-issue-confirm]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await API.updateIssue(Number(btn.dataset.issueConfirm), { status: "Confirmed Outage", suspected_outage: true });
      await loadCoreData();
      toast("Outage confirmed and staff notified", "success");
      render();
    });
  });

  document.querySelectorAll("[data-issue-resolve]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      await API.updateIssue(Number(btn.dataset.issueResolve), { status: "Resolved", resolve_linked_tickets: true });
      await loadCoreData();
      toast("Issue group & linked tickets resolved", "success");
      render();
    });
  });

  document.querySelectorAll("[data-unlink-ticket]").forEach((btn) => {
    btn.addEventListener("click", async (e) => {
      e.stopPropagation();
      await API.unlinkIssueTicket(Number(btn.dataset.unlinkGroup), Number(btn.dataset.unlinkTicket));
      State.issues = await API.issues();
      toast("Ticket unlinked from group");
      render();
    });
  });

  // Customers
  const custSearch = document.getElementById("cust-search");
  if (custSearch) {
    let t;
    custSearch.addEventListener("input", () => {
      clearTimeout(t);
      t = setTimeout(async () => {
        State.customers = await API.customers(custSearch.value.trim());
        render();
        const el = document.getElementById("cust-search");
        if (el) { el.value = custSearch.value; el.focus(); }
      }, 280);
    });
  }

  const addCustBtn = document.getElementById("add-customer-btn");
  if (addCustBtn) addCustBtn.addEventListener("click", () => { State.modal = "add-customer"; render(); });

  document.querySelectorAll("[data-open-customer]").forEach((row) => {
    row.addEventListener("click", async () => {
      State.activeCustomer = await API.customerDetail(Number(row.dataset.openCustomer));
      State.modal = "customer-detail";
      render();
    });
  });

  const addCustForm = document.getElementById("add-customer-form");
  if (addCustForm) {
    addCustForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await API.createCustomer({
          full_name: document.getElementById("mc-name").value.trim(),
          phone: document.getElementById("mc-phone").value.trim(),
          email: document.getElementById("mc-email").value.trim() || null,
          area: document.getElementById("mc-area").value.trim(),
          plan_name: document.getElementById("mc-plan").value.trim(),
          address: document.getElementById("mc-address").value.trim() || null,
        });
        State.modal = null;
        State.customers = await API.customers();
        toast("Customer added successfully", "success");
        render();
      } catch (err) { toast(err.message, "error"); }
    });
  }

  // Staff
  const addStaffBtn = document.getElementById("add-staff-btn");
  if (addStaffBtn) addStaffBtn.addEventListener("click", () => { State.modal = "add-staff"; render(); });

  const addStaffForm = document.getElementById("add-staff-form");
  if (addStaffForm) {
    addStaffForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      try {
        await API.createUser({
          full_name: document.getElementById("ms-name").value.trim(),
          email: document.getElementById("ms-email").value.trim(),
          password: document.getElementById("ms-pass").value,
          role: document.getElementById("ms-role").value,
          department: document.getElementById("ms-dept").value,
        });
        State.modal = null;
        State.users = await API.users();
        toast("Staff account created", "success");
        render();
      } catch (err) { toast(err.message, "error"); }
    });
  }

  document.querySelectorAll("[data-toggle-user]").forEach((btn) => {
    btn.addEventListener("click", async () => {
      const active = btn.dataset.active === "true";
      await API.updateUser(Number(btn.dataset.toggleUser), { is_active: !active });
      State.users = await API.users();
      toast(`Account ${active ? "deactivated" : "activated"}`);
      render();
    });
  });

  // Audit Log filter
  const auditFilter = document.getElementById("audit-filter");
  if (auditFilter) {
    auditFilter.addEventListener("change", async () => {
      State.auditLogs = await API.auditLogs(auditFilter.value);
      render();
    });
  }

  // Ticket Drawer Actions
  const saveTicketBtn = document.getElementById("save-ticket-btn");
  if (saveTicketBtn && State.activeTicket) {
    saveTicketBtn.addEventListener("click", async () => {
      try {
        State.activeTicket = await API.updateTicket(State.activeTicket.id, {
          status: document.getElementById("td-status").value,
          priority: document.getElementById("td-priority").value,
          assigned_to_id: Number(document.getElementById("td-assignee").value),
          resolution_notes: document.getElementById("td-notes").value,
        });
        await loadCoreData();
        toast("Ticket updated", "success");
        render();
      } catch (err) { toast(err.message, "error"); }
    });
  }

  const escBtn = document.getElementById("toggle-escalate-btn");
  if (escBtn && State.activeTicket) {
    escBtn.addEventListener("click", async () => {
      State.activeTicket = await API.updateTicket(State.activeTicket.id, { is_escalated: !State.activeTicket.is_escalated });
      await loadCoreData();
      toast(State.activeTicket.is_escalated ? "Ticket escalated to management" : "Escalation cleared");
      render();
    });
  }

  const postCommentBtn = document.getElementById("post-comment-btn");
  if (postCommentBtn && State.activeTicket) {
    postCommentBtn.addEventListener("click", async () => {
      const msg = document.getElementById("comment-input").value.trim();
      if (!msg) return;
      State.activeTicket = await API.addComment(State.activeTicket.id, msg, true);
      await loadCoreData();
      toast("Update posted", "success");
      render();
    });
  }

  const useReplyBtn = document.getElementById("use-suggested-reply");
  if (useReplyBtn && State.activeTicket) {
    useReplyBtn.addEventListener("click", () => {
      document.getElementById("comment-input").value = State.activeTicket.suggested_response || "";
      document.getElementById("comment-input").focus();
    });
  }

  const copyReplyBtn = document.getElementById("copy-suggested-reply");
  if (copyReplyBtn && State.activeTicket) {
    copyReplyBtn.addEventListener("click", () => {
      navigator.clipboard?.writeText(State.activeTicket.suggested_response || "");
      toast("Suggested reply copied", "success");
    });
  }
}

init();
