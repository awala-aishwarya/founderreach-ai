import api from "./api";

import type {
  AuthResponse,
  User,
} from "../types";

export const authService = {
  async login(
    email: string,
    password: string
  ): Promise<AuthResponse> {
    const { data } = await api.post("/auth/login", {
      email,
      password,
    });

    return data;
  },

  async register(
    first_name: string,
    email: string,
    password: string
  ): Promise<AuthResponse> {
    const { data } = await api.post(
      "/auth/register",
      {
        first_name,
        email,
        password,
        consent_accepted: true,
      }
    );

    return data;
  },

  async demo(): Promise<AuthResponse> {
    const { data } = await api.post("/auth/demo");

    return data;
  },

  async me(): Promise<User> {
    const { data } = await api.get("/auth/me");

    return data;
  },
};