"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useRouter } from "next/navigation";

import { ApiError, apiFetch, type ProfileUpdate, type User } from "@/lib/api";

export const ME_KEY = ["auth", "me"] as const;

/** Oturumdaki kullanıcı. Oturum yoksa veya süresi dolduysa null döner. */
export function useCurrentUser() {
  return useQuery({
    queryKey: ME_KEY,
    queryFn: async () => {
      try {
        return await apiFetch<User>("/api/auth/me");
      } catch (e) {
        if (e instanceof ApiError && e.status === 401) return null;
        throw e;
      }
    },
    staleTime: 60_000,
  });
}

export function useLogin() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { email: string; password: string }) =>
      apiFetch<User>("/api/auth/login", { method: "POST", body: JSON.stringify(data) }),
    onSuccess: (user) => qc.setQueryData(ME_KEY, user),
  });
}

export function useRegister() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: { email: string; password: string; display_name: string }) =>
      apiFetch<User>("/api/auth/register", { method: "POST", body: JSON.stringify(data) }),
    onSuccess: (user) => qc.setQueryData(ME_KEY, user),
  });
}

export function useLogout() {
  const qc = useQueryClient();
  const router = useRouter();
  return useMutation({
    mutationFn: () => apiFetch<void>("/api/auth/logout", { method: "POST" }),
    onSettled: () => {
      qc.setQueryData(ME_KEY, null);
      router.replace("/login");
    },
  });
}

/** Profil ve hedefler (P06-T07): yalnızca gönderilen alanlar değişir. */
export function useUpdateProfile() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: ProfileUpdate) =>
      apiFetch<User>("/api/auth/me", { method: "PATCH", body: JSON.stringify(data) }),
    onSuccess: (user) => qc.setQueryData(ME_KEY, user),
  });
}
