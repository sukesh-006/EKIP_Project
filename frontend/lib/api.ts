const rawApiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const API_URL = rawApiUrl.replace(/\/+$/, "");

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("ekip_token");
}

export function setToken(token: string) {
  localStorage.setItem("ekip_token", token);
}

export function clearToken() {
  localStorage.removeItem("ekip_token");
  localStorage.removeItem("ekip_user");
}

export function getStoredUser(): any | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem("ekip_user");
  return raw ? JSON.parse(raw) : null;
}

export function setStoredUser(user: any) {
  localStorage.setItem("ekip_user", JSON.stringify(user));
}

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

function parseErrorMessage(body: any, fallback: string): string {
  if (!body) return fallback;
  if (typeof body.detail === "string") return body.detail;
  if (Array.isArray(body.detail)) {
    return body.detail
      .map((item: any) => (item.msg ? `${item.loc?.slice(-1)[0] || "field"}: ${item.msg}` : JSON.stringify(item)))
      .join("; ");
  }
  if (typeof body.message === "string") return body.message;
  return fallback;
}

async function request(path: string, options: RequestInit = {}) {
  const token = getToken();
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  };
  if (!(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const cleanPath = path.startsWith("/") ? path : `/${path}`;
  const res = await fetch(`${API_URL}${cleanPath}`, { ...options, headers });

  if (!res.ok) {
    let detail = res.statusText || "Request failed";
    try {
      const body = await res.json();
      detail = parseErrorMessage(body, detail);
    } catch {
      // ignore parse errors
    }
    throw new ApiError(detail, res.status);
  }

  if (res.status === 204) return null;
  const contentType = res.headers.get("content-type") || "";
  if (contentType.includes("application/json")) return res.json();
  return res.text();
}

export const api = {
  get: (path: string) => request(path, { method: "GET" }),
  post: (path: string, body?: any) =>
    request(path, { method: "POST", body: body instanceof FormData ? body : JSON.stringify(body) }),
  put: (path: string, body?: any) =>
    request(path, { method: "PUT", body: body instanceof FormData ? body : JSON.stringify(body) }),
  patch: (path: string, body?: any) =>
    request(path, { method: "PATCH", body: body instanceof FormData ? body : JSON.stringify(body) }),
  del: (path: string) => request(path, { method: "DELETE" }),

  login: (email: string, password: string) => {
    const form = new URLSearchParams();
    form.set("username", email);
    form.set("password", password);
    return fetch(`${API_URL}/api/auth/login`, {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: form.toString(),
    }).then(async (res) => {
      if (!res.ok) {
        const body = await res.json().catch(() => ({}));
        const detail = parseErrorMessage(body, "Login failed");
        throw new ApiError(detail, res.status);
      }
      return res.json();
    });
  },
};

export { ApiError, API_URL };
