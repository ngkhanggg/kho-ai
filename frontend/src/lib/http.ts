import { toApiError } from "@/lib/apiErrors";

type Options = { method?: string; body?: unknown; signal?: AbortSignal };

let onUnauthorized: (() => void) | null = null;

export function setUnauthorizedHandler(handler: (() => void) | null) {
  onUnauthorized = handler;
}

// The ONE place that calls fetch for the app's JSON API.
// Every failed response becomes an ApiError (use errorMessage(e) to show it).
async function http<T>(
  url: string,
  { method = "GET", body, signal }: Options = {},
): Promise<T> {
  // Keep late responses tied to the session that sent the request.
  const handleExpiry = onUnauthorized;
  const res = await fetch(url, {
    method,
    signal,
    credentials: "include",
    headers: body === undefined ? undefined : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (res.status === 401 && !url.startsWith("/api/v1/auth/")) {
    handleExpiry?.();
  }
  if (!res.ok) throw await toApiError(res);
  return res.status === 204 ? (undefined as T) : res.json();
}

export const api = {
  get: <T>(url: string, signal?: AbortSignal) => http<T>(url, { signal }),
  post: <T>(url: string, body?: unknown) => http<T>(url, { method: "POST", body }),
  patch: <T>(url: string, body: unknown) => http<T>(url, { method: "PATCH", body }),
  delete: <T = void>(url: string) => http<T>(url, { method: "DELETE" }),
};
