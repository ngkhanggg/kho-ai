import { createContext, useContext, useEffect, useLayoutEffect, useState, type ReactNode } from "react";
import * as auth from "@/api/authApi";
import { ApiError } from "@/lib/apiErrors";
import type { LoginPayload, SessionResponse } from "@/types/auth";
import { setUnauthorizedHandler } from "@/lib/http";

type SessionState = "checking" | "expired" | "unavailable" | null | SessionResponse;

type Auth = {
  session: SessionState;
  login: (payload: LoginPayload) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<Auth | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<SessionState>("checking");

  useEffect(() => {
    const controller = new AbortController();
    const { signal } = controller;
    auth.getSession(signal).then(
      (current) => {
        if (!signal.aborted) setSession(current);
      },
      (error) => {
        if (!signal.aborted) {
          setSession(error instanceof ApiError && error.status === 401 ? null : "unavailable");
        }
      },
    );
    return () => controller.abort();
  }, []);

  useLayoutEffect(() => {
    if (!session || typeof session !== "object") return;
    setUnauthorizedHandler(() => {
      setSession(current => current === session ? "expired" : current);
    });
    return () => setUnauthorizedHandler(null);
  }, [session]);

  async function login(payload: LoginPayload) {
    await auth.login(payload);
    setSession(await auth.getSession());
  }

  async function logout() {
    try {
      await auth.logout();
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 401)) throw error;
    }
    setSession(null);
  }

  return (
    <AuthContext.Provider value={{ session, login, logout }}>
      {session === "checking" ? <p role="status">Checking session…</p> : children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth must be used inside AuthProvider");
  return context;
}
