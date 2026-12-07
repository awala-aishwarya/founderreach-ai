import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import type { ReactNode } from "react";

import { authService } from "../services/auth";
import { TOKEN_KEY } from "../services/api";

import type {
  AuthResponse,
  User,
} from "../types";

interface AuthContextValue {
  user: User | null;
  loading: boolean;

  login: (
    email: string,
    password: string
  ) => Promise<void>;

  register: (
    name: string,
    email: string,
    password: string
  ) => Promise<void>;

  demoLogin: () => Promise<void>;

  logout: () => void;

  refreshUser: () => Promise<void>;
}

const AuthContext =
  createContext<AuthContextValue | undefined>(
    undefined
  );

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] =
    useState<User | null>(null);

  const [loading, setLoading] =
    useState(true);

  function logout() {
    sessionStorage.removeItem(TOKEN_KEY);
    setUser(null);
  }

  function saveSession(
    response: AuthResponse
  ) {
    sessionStorage.setItem(
      TOKEN_KEY,
      response.access_token
    );

    setUser(response.user);
  }

  useEffect(() => {
    let active = true;

    async function restoreSession() {
      const token =
        sessionStorage.getItem(TOKEN_KEY);

      if (!token) {
        if (active) setLoading(false);
        return;
      }

      try {
        const currentUser =
          await authService.me();

        if (active) {
          setUser(currentUser);
        }
      } catch {
        if (active) logout();
      } finally {
        if (active) setLoading(false);
      }
    }

    restoreSession();

    window.addEventListener(
      "founderreach:unauthorized",
      logout
    );

    return () => {
      active = false;

      window.removeEventListener(
        "founderreach:unauthorized",
        logout
      );
    };
  }, []);

  async function login(
    email: string,
    password: string
  ) {
    const response =
      await authService.login(email, password);

    saveSession(response);
  }

  async function register(
    name: string,
    email: string,
    password: string
  ) {
    const response =
      await authService.register(
        name,
        email,
        password
      );

    saveSession(response);
  }

  async function demoLogin() {
    const response = await authService.demo();

    saveSession(response);
  }

  async function refreshUser() {
    const currentUser = await authService.me();

    setUser(currentUser);
  }

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        register,
        demoLogin,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used within AuthProvider"
    );
  }

  return context;
}