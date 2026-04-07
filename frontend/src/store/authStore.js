import { create } from "zustand";
import { persist } from "zustand/middleware";
import { fetchMe, loginRequest, registerRequest } from "../api/authApi.js";

const initialState = {
  accessToken: null,
  refreshToken: null,
  user: null,
  loading: false,
  error: null,
};

export const useAuthStore = create(
  persist(
    (set, get) => ({
      ...initialState,
      setTokens: (accessToken, refreshToken) => set({ accessToken, refreshToken }),
      setUser: (user) => set({ user }),
      clearSession: () =>
        set({
          accessToken: null,
          refreshToken: null,
          user: null,
          error: null,
        }),
      login: async (email, password) => {
        set({ loading: true, error: null });
        try {
          const tokens = await loginRequest({ email, password });
          set({
            accessToken: tokens.access_token,
            refreshToken: tokens.refresh_token,
            loading: false,
          });
          const me = await fetchMe();
          set({ user: me });
          return true;
        } catch (e) {
          set({
            loading: false,
            error: e.response?.data?.detail || "Login failed",
          });
          return false;
        }
      },
      register: async (payload) => {
        set({ loading: true, error: null });
        try {
          const tokens = await registerRequest(payload);
          set({
            accessToken: tokens.access_token,
            refreshToken: tokens.refresh_token,
            loading: false,
          });
          const me = await fetchMe();
          set({ user: me });
          return true;
        } catch (e) {
          set({
            loading: false,
            error: e.response?.data?.detail || "Registration failed",
          });
          return false;
        }
      },
      loadUser: async () => {
        const { accessToken } = get();
        if (!accessToken) return;
        try {
          const me = await fetchMe();
          set({ user: me });
        } catch {
          get().logout();
        }
      },
      logout: () => {
        try {
          localStorage.removeItem("medicore-auth");
        } catch {
          // private mode / quota weirdness
        }
        get().clearSession();
      },
      hasRole: (name) => {
        const roles = get().user?.roles || [];
        return roles.some((r) => r.name.toLowerCase() === name.toLowerCase());
      },
    }),
    {
      name: "medicore-auth",
      partialize: (s) => ({
        accessToken: s.accessToken,
        refreshToken: s.refreshToken,
      }),
    },
  ),
);
