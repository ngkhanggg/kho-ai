import { api } from "@/lib/http";
import type {
  LoginPayload, LoginResponse, RegisterPayload, RegisterResponse, SessionResponse,
} from "@/types/auth";

const AUTH = "/api/v1/auth";

export function register(payload: RegisterPayload) {
  return api.post<RegisterResponse>(`${AUTH}/register`, payload);
}

export function login(payload: LoginPayload) {
  return api.post<LoginResponse>(`${AUTH}/login`, payload);
}

export function getSession(signal?: AbortSignal) {
  return api.get<SessionResponse>(`${AUTH}/session`, signal);
}

export function logout() {
  return api.post<void>(`${AUTH}/logout`);
}
