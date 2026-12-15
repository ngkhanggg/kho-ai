import type {
  LoginPayload,
  LoginResponse,
  RegisterPayload,
  RegisterResponse,
  SessionResponse,
} from "../types/types";
import { api } from "../../../lib/http";

const API_URL = "/api/v1";

export const register = (payload: RegisterPayload) =>
  api.post<RegisterResponse>(`${API_URL}/auth/register`, payload);

export const login = (payload: LoginPayload) =>
  api.post<LoginResponse>(`${API_URL}/auth/login`, payload);

export const getSession = () => 
  api.get<SessionResponse>(`${API_URL}/auth/session`);

export async function logout(): Promise<void> {
  try {
    await api.post<void>(`${API_URL}/auth/logout`, {});
  } catch {
    // Nothing here.
  }
}