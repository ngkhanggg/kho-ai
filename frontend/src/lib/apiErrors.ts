

export class ApiError extends Error {
  status: number;
  detail: unknown;

  constructor(status: number, detail: unknown) {
    super(typeof detail === "string" ? detail : `Request failed (${status})`);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

export async function toApiError(res: Response): Promise<ApiError> {
  let detail: unknown;
  try {
    detail = (await res.json())?.detail;
  } catch {
    detail = undefined;
  }
  return new ApiError(res.status, detail);
}

type ValidationItem = { loc: (string | number)[]; msg: string };

// Narrowing the 422 validation items (type guard instead of `d.msg` on any)
function isValidationItem(x: unknown): x is ValidationItem {
  if (typeof x !== "object" || x === null) return false;
  const o = x as Record<string, unknown>;
  return Array.isArray(o.loc) && typeof o.msg === "string";
}

export function errorMessage(e: unknown, fallback = "Something went wrong"): string {
  if (e instanceof TypeError) return "Can't reach the server. Check your connection.";

  // Handles 400, 404 and 409, if detail is a string, return it
  const detail =
    e instanceof ApiError ? e.detail : (e as { detail?: unknown } | null)?.detail;

  if (typeof detail === "string" && detail.trim()) return detail; // 400/401/404/409

// Handles 422 validation, if detail is an array of message, join each of those message and return the string
  if (Array.isArray(detail)) {                                    // 422
    const msgs = detail.filter(isValidationItem).map((d) => d.msg);
    if (msgs.length > 0) return msgs.join(", ");
  }

  if (e instanceof ApiError && e.status >= 500) return "Server Error. Please try again.";

  // Safe default for everything else
  return fallback;
}

export function fieldErrors(e: unknown): Record<string, string> {
  const out: Record<string, string> = {};
  if (!(e instanceof ApiError) || !Array.isArray(e.detail)) return out;

  for (const item of e.detail) {
    if (!isValidationItem(item)) continue;
    
    // For nested fields
    // "_form" = an error with no specific field
    const field = item.loc.length > 1 ? String(item.loc[item.loc.length - 1]) : "_form";
    out[field] ??= item.msg; // keep the first message per field
  }
  return out; 
}

// ignore cancelled request
export const isAbortError = (e: unknown): boolean =>
  e instanceof DOMException && e.name === "AbortError";