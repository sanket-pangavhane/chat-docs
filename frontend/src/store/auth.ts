import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { User } from '@/types';
import { authService } from '@/services/auth';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  setAuth: (user: User, token: string) => void;
  logout: () => void;
  initializeAuth: () => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      setAuth: (user, token) => {
        if (typeof window !== 'undefined') {
          localStorage.setItem('token', token);
          // Set cookie with proper security settings
          document.cookie = `token=${token}; path=/; max-age=86400; SameSite=Lax`; // 24 hours
        }
        set({ user, token, isAuthenticated: true });
      },
      logout: () => {
        if (typeof window !== 'undefined') {
          localStorage.removeItem('token');
          document.cookie = 'token=; path=/; expires=Thu, 01 Jan 1970 00:00:01 GMT';
        }
        set({ user: null, token: null, isAuthenticated: false });
      },
      initializeAuth: async () => {
        if (typeof window !== 'undefined') {
          const token = localStorage.getItem('token');
          if (token) {
            try {
              // Set token first so API calls can use it
              set({ token });
              // Small delay to ensure token is set before API call
              await new Promise(resolve => setTimeout(resolve, 100));
              const user = await authService.getCurrentUser();
              set({ user, token, isAuthenticated: true });
            } catch {
              // Token is invalid, clear it
              localStorage.removeItem('token');
              document.cookie = 'token=; path=/; expires=Thu, 01 Jan 1970 00:00:01 GMT';
              set({ user: null, token: null, isAuthenticated: false });
            }
          }
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ user: state.user, token: state.token }),
      skipHydration: true,
    }
  )
);
