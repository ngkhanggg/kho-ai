import { createContext, useContext, useState, useEffect, type ReactNode } from "react";
import { login as apiLogin, logout as apiLogout, getSession } from "./api/authApi";
import type { LoginPayload, SessionResponse } from "./types/types";

export type AuthCtx = {
  isAuthenticated: boolean | null;
  session: SessionResponse | null;
  login: (payload: LoginPayload) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthCtx | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [isAuthenticated, setIsAuthenticated] = useState<boolean | null>(null);
  const [session, setSession] = useState<SessionResponse | null>(null);

  useEffect(() => {
    getSession()
      .then((s) => { setSession(s); setIsAuthenticated(true); })
      .catch(() => setIsAuthenticated(false));
  }, []);

  const login = async (payload: LoginPayload) => {
    await apiLogin(payload);
    setIsAuthenticated(true);
  };

  const logout = async () => {
    await apiLogout();
    setIsAuthenticated(false);
  };

  return (
    <AuthContext.Provider value={{ isAuthenticated, session, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used inside AuthProvider");
  return ctx;
};