// ---------------------------------------------------------------
// Central place for talking to the FastAPI backend.
// Change API_BASE if your backend runs somewhere other than :8000.
// ---------------------------------------------------------------
const API_BASE = "http://127.0.0.1:8000";

// ---------- token / user storage ----------

function getToken() {
    return localStorage.getItem("token");
}

function setToken(token) {
    localStorage.setItem("token", token);
}

function getUser() {
    const raw = localStorage.getItem("user");
    return raw ? JSON.parse(raw) : null;
}

function setUser(user) {
    localStorage.setItem("user", JSON.stringify(user));
}

function clearAuth() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
}

function isLoggedIn() {
    return !!getToken();
}

function isAdmin() {
    const user = getUser();
    return !!(user && user.is_admin);
}

// Redirect helpers used at the top of pages that need protecting.
function requireAuth() {
    if (!isLoggedIn()) {
        window.location.href = "login.html";
    }
}

function requireAdmin() {
    if (!isLoggedIn() || !isAdmin()) {
        window.location.href = "index.html";
    }
}

// ---------- generic request helper ----------

/**
 * @param {string} path - e.g. "/products"
 * @param {object} opts
 *   method: "GET" | "POST" | "PUT" | "DELETE"
 *   body: object to send as JSON (ignored for isForm requests)
 *   form: a FormData instance, sent as-is (for file uploads)
 *   auth: true to attach the Bearer token
 */
async function apiRequest(path, { method = "GET", body = null, form = null, auth = false } = {}) {
    const headers = {};

    if (!form && body !== null) {
        headers["Content-Type"] = "application/json";
    }
    if (auth) {
        const token = getToken();
        if (token) headers["Authorization"] = `Bearer ${token}`;
    }

    const res = await fetch(`${API_BASE}${path}`, {
        method,
        headers,
        body: form ? form : body !== null ? JSON.stringify(body) : undefined,
    });

    if (res.status === 204) {
        return null;
    }

    let data = null;
    const text = await res.text();
    if (text) {
        try {
            data = JSON.parse(text);
        } catch {
            data = text;
        }
    }

    if (!res.ok) {
        let message = `Request failed (${res.status})`;
        if (data && data.detail) {
            message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
        }
        throw new Error(message);
    }

    return data;
}

// Login uses OAuth2's form-encoded convention, not JSON.
async function apiLogin(email, password) {
    const params = new URLSearchParams();
    params.append("username", email);
    params.append("password", password);

    const res = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: params,
    });

    const data = await res.json();
    if (!res.ok) {
        throw new Error(data.detail || "Login failed");
    }
    return data; // { access_token, token_type }
}

// ---------- small UI helpers reused across pages ----------

function showAlert(container, message, type = "error") {
    if (!container) return;
    container.innerHTML = `<div class="alert alert-${type}">${escapeHtml(message)}</div>`;
}

function clearAlert(container) {
    if (container) container.innerHTML = "";
}

function escapeHtml(str) {
    const div = document.createElement("div");
    div.textContent = String(str);
    return div.innerHTML;
}

function formatPrice(value) {
    return `$${Number(value).toFixed(2)}`;
}

function imageUrl(path) {
    if (!path) return "";
    return path.startsWith("http") ? path : `${API_BASE}${path}`;
}