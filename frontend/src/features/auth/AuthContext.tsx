"use client";

import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useState,
} from "react";

import { authApi } from "@/lib/api";
import type { AuthResponse } from "@/types/auth";

interface AuthContextType {
  user: AuthResponse | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthResponse | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem("aej_auth");
    if (stored) {
      setUser(JSON.parse(stored));
    }
    setIsLoading(false);
  }, []);

  const persistUser = useCallback((auth: AuthResponse) => {
    localStorage.setItem("aej_auth", JSON.stringify(auth));
    setUser(auth);
  }, []);

  const login = useCallback(
    async (email: string, password: string) => {
      const response = (await authApi.login({ email, password })) as AuthResponse;
      persistUser(response);
    },
    [persistUser]
  );

  const register = useCallback(
    async (email: string, password: string) => {
      const response = (await authApi.register({
        email,
        password,
      })) as AuthResponse;
      persistUser(response);
    },
    [persistUser]
  );

  const logout = useCallback(async () => {
    if (user?.refresh_token) {
      await authApi.logout(user.refresh_token).catch(() => {
        // Ignore logout errors and clear local state anyway
      });
    }
    localStorage.removeItem("aej_auth");
    setUser(null);
  }, [user]);

  return (
    <AuthContext.Provider value={{ user, isLoading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
