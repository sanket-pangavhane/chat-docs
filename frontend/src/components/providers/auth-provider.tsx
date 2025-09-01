'use client';

import { useEffect } from 'react';
import { useAuthStore } from '@/store/auth';

export function AuthProvider({ children }: Readonly<{ children: React.ReactNode }>) {
  const initializeAuth = useAuthStore((state) => state.initializeAuth);

  useEffect(() => {
    initializeAuth().catch(console.error);
  }, [initializeAuth]);

  return <>{children}</>;
}
