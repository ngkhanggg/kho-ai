import type {
  LoginPayload,
  LoginResponse,
  RegisterPayload,
  RegisterResponse,
  SessionResponse,
} from "../types/types";
import { getToken, clearToken, setToken } from "../../../lib/token";
import { api } from "../../../lib/http";

const API_URL = "/api/v1";

export const register = (payload: RegisterPayload) =>
  api.post<RegisterResponse>(`${API_URL}/auth/register`, payload);

export async function login(payload: LoginPayload): Promise<LoginResponse> {
  const data = await api.post<LoginResponse>(`${API_URL}/auth/login`, payload);
  setToken(data.access_token);
  return data;
}

export const getSession = () => 
  api.get<SessionResponse>(`${API_URL}/auth/session`);

export async function logout(): Promise<void> {
  try {
    await api.post<void>(`${API_URL}/auth/logout`, {});
  } finally {
    clearToken();
  }
}