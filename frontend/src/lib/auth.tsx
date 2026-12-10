"use client";

import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import {
  User,
  getMe,
  login as apiLogin,
  logout as apiLogout,
  signup as apiSignup,
} from "@/lib/api";

const TOKEN_STORAGE_KEY = "text_analyzer_jwt";

interface AuthContextValue {
  user: User | null;
  token: string | null;
  isLoading: boolean;
  loginUser: (email: string, password: string) => Promise<void>;
  signupUser: (email: string, password: string) => Promise<void>;
  logoutUser: () => Promise<void>;
  clearSession: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    setToken(null);
    setUser(null);
  }, []);

  useEffect(() => {
    let active = true;

    const hydrateSession = async () => {
      await Promise.resolve();
      const storedToken = localStorage.getItem(TOKEN_STORAGE_KEY);
      if (!storedToken) {
        if (active) setIsLoading(false);
        return;
      }

      try {
        const me = await getMe(storedToken);
        if (!active) return;
        setToken(storedToken);
        setUser(me);
      } catch {
        if (!active) return;
        localStorage.removeItem(TOKEN_STORAGE_KEY);
        setToken(null);
        setUser(null);
      } finally {
        if (active) setIsLoading(false);
      }
    };

    void hydrateSession();

    return () => {
      active = false;
    };
  }, []);

  const loginUser = useCallback(async (email: string, password: string) => {
    const res = await apiLogin(email, password);
    localStorage.setItem(TOKEN_STORAGE_KEY, res.access_token);
    setToken(res.access_token);
    setUser(res.user);
  }, []);

  const signupUser = useCallback(async (email: string, password: string) => {
    const res = await apiSignup(email, password);
    localStorage.setItem(TOKEN_STORAGE_KEY, res.access_token);
    setToken(res.access_token);
    setUser(res.user);
  }, []);

  const logoutUser = useCallback(async () => {
    if (token) {
      try {
        await apiLogout(token);
      } catch {
        // Ignore network/revocation errors on client logout and still clear local state
      }
    }
    clearSession();
  }, [token, clearSession]);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isLoading,
        loginUser,
        signupUser,
        logoutUser,
        clearSession,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth must be used inside an AuthProvider");
  }
  return ctx;
}
