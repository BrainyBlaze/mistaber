// dashboard/frontend/src/stores/authStore.ts
import { create } from "zustand";
import { persist } from "zustand/middleware";

function isTokenValid(token: string | null): boolean {
  if (!token) return false;
  try {
    const payload = JSON.parse(atob(token.split(".")[1]));
    // Check if token is expired (exp is in seconds, Date.now() is in ms)
    return payload.exp * 1000 > Date.now();
  } catch {
    return false;
  }
}

export interface User {
  id: string;
  username: string;
  email: string;
}

interface AuthState {
  token: string | null;
  user: User | null;
  isAuthenticated: boolean;
  setAuth: (token: string, user: User) => void;
  clearAuth: () => void;
  checkAndClearExpiredToken: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      token: null,
      user: null,
      isAuthenticated: false,
      setAuth: (token, user) => set({ token, user, isAuthenticated: true }),
      clearAuth: () => set({ token: null, user: null, isAuthenticated: false }),
      checkAndClearExpiredToken: () => {
        const token = get().token;
        if (token && !isTokenValid(token)) {
          set({ token: null, user: null, isAuthenticated: false });
        }
      },
    }),
    {
      name: "auth-storage",
      onRehydrateStorage: () => (state) => {
        // Called after hydration - check token validity
        if (state && state.token && !isTokenValid(state.token)) {
          state.clearAuth();
        }
      },
    },
  ),
);
