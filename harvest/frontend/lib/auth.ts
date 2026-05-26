"use client";

import { create } from "zustand";
import { apiClient, type UserResponse } from "./api-client";

interface AuthState {
  user: UserResponse | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (
    email: string,
    username: string,
    password: string
  ) => Promise<void>;
  logout: () => void;
  setUser: (user: UserResponse) => void;
  refreshToken: () => Promise<void>;
  loadFromStorage: () => void;
}

export const useAuthStore = create<AuthState>((set, get) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  isLoading: false,

  login: async (email: string, password: string) => {
    set({ isLoading: true });
    try {
      const response = await apiClient.auth.login({ email, password });
      const { access_token, refresh_token } = response.data;
      localStorage.setItem("auth_token", access_token);
      localStorage.setItem("refresh_token", refresh_token);
      set({ token: access_token, isAuthenticated: true });
      const meResponse = await apiClient.auth.getMe();
      set({ user: meResponse.data, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  register: async (email: string, username: string, password: string) => {
    set({ isLoading: true });
    try {
      const response = await apiClient.auth.register({
        email,
        username,
        password,
      });
      const { access_token, refresh_token } = response.data;
      localStorage.setItem("auth_token", access_token);
      localStorage.setItem("refresh_token", refresh_token);
      set({ token: access_token, isAuthenticated: true });
      const meResponse = await apiClient.auth.getMe();
      set({ user: meResponse.data, isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  logout: () => {
    localStorage.removeItem("auth_token");
    localStorage.removeItem("refresh_token");
    set({ user: null, token: null, isAuthenticated: false });
  },

  setUser: (user: UserResponse) => {
    set({ user });
  },

  refreshToken: async () => {
    const refreshToken = localStorage.getItem("refresh_token");
    if (!refreshToken) {
      get().logout();
      return;
    }
    try {
      const response = await apiClient.auth.refresh(refreshToken);
      const { access_token, refresh_token } = response.data;
      localStorage.setItem("auth_token", access_token);
      localStorage.setItem("refresh_token", refresh_token);
      set({ token: access_token, isAuthenticated: true });
    } catch {
      get().logout();
    }
  },

  loadFromStorage: () => {
    if (typeof window === "undefined") return;
    const token = localStorage.getItem("auth_token");
    if (token) {
      set({ token, isAuthenticated: true });
      apiClient.auth
        .getMe()
        .then((res) => set({ user: res.data }))
        .catch(() => get().logout());
    }
  },
}));
