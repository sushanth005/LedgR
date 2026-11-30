import { createContext, useContext, useState, useCallback, useEffect, type ReactNode } from "react";
import type { Session } from "../types";
import { api, ApiClientError } from "../api";

interface AuthState {
  session: Session | null;
  loading: boolean;
  error: string | null;
  startDemo: (sampleData?: boolean) => Promise<void>;
  resetDemo: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  register: (data: { email: string; password: string; display_name: string; business_name: string; category: string; locale?: string }) => Promise<void>;
  logout: () => Promise<void>;
  refresh: () => Promise<void>;
}

const AuthContext = createContext<AuthState | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const refresh = useCallback(async () => {
    try {
      const s = await api.getSession();
      setSession(s);
      setError(null);
    } catch {
      setSession(null);
    }
  }, []);

  useEffect(() => {
    refresh().finally(() => setLoading(false));
  }, [refresh]);

  const startDemo = useCallback(async (sampleData = false) => {
    setError(null);
    try {
      const s = await api.createDemo(sampleData);
      setSession(s);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : "Failed to start demo");
    }
  }, []);

  const resetDemo = useCallback(async () => {
    const next = await api.resetDemo();
    setSession(next);
  }, []);

  const login = useCallback(async (email: string, password: string) => {
    setError(null);
    try {
      const s = await api.login(email, password);
      setSession(s);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : "Login failed");
      throw e;
    }
  }, []);

  const register = useCallback(async (data: { email: string; password: string; display_name: string; business_name: string; category: string; locale?: string }) => {
    setError(null);
    try {
      const s = await api.register(data);
      setSession(s);
    } catch (e) {
      setError(e instanceof ApiClientError ? e.message : "Registration failed");
      throw e;
    }
  }, []);

  const logoutFn = useCallback(async () => {
    try { await api.logout(); } catch { /* ok */ }
    setSession(null);
  }, []);

  return (
    <AuthContext.Provider value={{ session, loading, error, startDemo, resetDemo, login, register, logout: logoutFn, refresh }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthState {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
