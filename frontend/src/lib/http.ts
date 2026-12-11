import { toApiError } from "./apiErrors";
import { getToken } from "./token";

type Options = { method?: string; body?: unknown; signal?: AbortSignal };

let onUnauthorized: (() => void) | null = null;

export const setUnauthorizedHandler = (fn: (() => void) | null) => {
  onUnauthorized = fn;
};

// The ONE place that calls fetch for the app's JSON API.
// Every failed response becomes an ApiError (use errorMessage(e) to show it).
async function http<T>(
  url: string,
  { method = "GET", body, signal }: Options = {},
): Promise<T> {
  const headers: Record<string, string> = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  const res = await fetch(url, {
    method,
    signal,
    credentials: "same-origin",
    headers,
    body: body === undefined ? undefined : JSON.stringify(body),
  });

  if (res.status === 401 && !url.includes("/auth/")) onUnauthorized?.();
  if (!res.ok) throw await toApiError(res);
  return res.status === 204 ? (undefined as T) : res.json();
}

export const api = {
  get: <T>(url: string, signal?: AbortSignal) => http<T>(url, { signal }),
  post: <T>(url: string, body: unknown) => http<T>(url, { method: "POST", body }),
  patch: <T>(url: string, body: unknown) => http<T>(url, { method: "PATCH", body }),
  delete: <T = void>(url: string) => http<T>(url, { method: "DELETE" }),
};
