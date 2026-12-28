/* ClientDesk API client with JWT handling */
const API = {
  getToken() {
    return localStorage.getItem("clientdesk_token");
  },
  setToken(token) {
    if (token) localStorage.setItem("clientdesk_token", token);
    else localStorage.removeItem("clientdesk_token");
  },
  async request(path, options = {}) {
    const headers = Object.assign(
      { "Content-Type": "application/json" },
      options.headers || {}
    );
    const token = this.getToken();
    if (token && !options.skipAuth) {
      headers["Authorization"] = `Bearer ${token}`;
    }
    const res = await fetch(path, {
      ...options,
      headers,
      body: options.body && typeof options.body !== "string"
        ? JSON.stringify(options.body)
        : options.body,
    });

    if (res.status === 204) return null;

    let data = null;
    try {
      data = await res.json();
    } catch {
      data = null;
    }

    if (!res.ok) {
      if (res.status === 401 && !options.skipAuth && window.onUnauthorized) {
        window.onUnauthorized();
      }
      const msg = (data && (data.detail || data.message)) || `Request failed (${res.status})`;
      throw new Error(typeof msg === "string" ? msg : JSON.stringify(msg));
    }
    return data;
  },

  // Public
  health: () => API.request("/api/health", { skipAuth: true }),
  publicTrack: (ticketCode, phoneLast4 = "") => {
    const params = new URLSearchParams({ ticket_code: ticketCode });
    if (phoneLast4) params.set("phone_last4", phoneLast4);
    return API.request(`/api/public/track?${params.toString()}`, { skipAuth: true });
  },

  // Auth & Users
  login: (email, password) =>
    API.request("/api/auth/login", { method: "POST", body: { email, password }, skipAuth: true }),
  me: () => API.request("/api/auth/me"),
  users: () => API.request("/api/auth/users"),
  createUser: (payload) => API.request("/api/auth/users", { method: "POST", body: payload }),
  updateUser: (id, payload) => API.request(`/api/auth/users/${id}`, { method: "PATCH", body: payload }),

  // Tickets
  tickets: (params = {}) => {
    const qs = new URLSearchParams();
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== "" && v !== "All" && v !== false) {
        qs.set(k, String(v));
      }
    });
    const suffix = qs.toString() ? `?${qs.toString()}` : "";
    return API.request(`/api/tickets${suffix}`);
  },
  ticketDetail: (id) => API.request(`/api/tickets/${id}`),
  analyzePreview: (payload) =>
    API.request("/api/tickets/analyze-preview", { method: "POST", body: payload }),
  createTicket: (payload) => API.request("/api/tickets", { method: "POST", body: payload }),
  updateTicket: (id, payload) => API.request(`/api/tickets/${id}`, { method: "PATCH", body: payload }),
  addComment: (id, message, markFirstResponse = true) =>
    API.request(`/api/tickets/${id}/comments`, {
      method: "POST",
      body: { message, mark_first_response: markFirstResponse },
    }),

  // Customers
  customers: (search = "") => {
    const suffix = search ? `?search=${encodeURIComponent(search)}` : "";
    return API.request(`/api/customers${suffix}`);
  },
  customerDetail: (id) => API.request(`/api/customers/${id}`),
  createCustomer: (payload) => API.request("/api/customers", { method: "POST", body: payload }),

  // Issue Groups
  issues: () => API.request("/api/issues"),
  updateIssue: (id, payload) => API.request(`/api/issues/${id}`, { method: "PATCH", body: payload }),
  unlinkIssueTicket: (groupId, ticketId) =>
    API.request(`/api/issues/${groupId}/unlink/${ticketId}`, { method: "POST" }),

  // Dashboard
  metrics: () => API.request("/api/dashboard/metrics"),
  slaSweep: () => API.request("/api/dashboard/sla-sweep", { method: "POST" }),
  notifications: () => API.request("/api/dashboard/notifications"),
  markNotificationRead: (id) => API.request(`/api/dashboard/notifications/${id}/read`, { method: "POST" }),
  markAllNotificationsRead: () => API.request("/api/dashboard/notifications/read-all", { method: "POST" }),
  auditLogs: (actionType = "All") => {
    const suffix = actionType && actionType !== "All" ? `?action_type=${encodeURIComponent(actionType)}` : "";
    return API.request(`/api/dashboard/audit-logs${suffix}`);
  },
};
