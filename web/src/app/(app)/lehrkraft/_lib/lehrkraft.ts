// Öğretmen modülünün web tarafı (P08). Bu klasör A4 akışına ait (P23 §3).
import { useQuery } from "@tanstack/react-query";

import { ApiError, apiFetch, type Role } from "@/lib/api";

/** Öğretmen menüsü ve sayfaları bu rollere açıktır (API'de de aynı kural: classes/deps.py). */
export const LEHRKRAFT_ROLES: readonly Role[] = ["lehrkraft", "admin"];

export function isLehrkraft(role: Role | null | undefined): boolean {
  return role != null && LEHRKRAFT_ROLES.includes(role);
}

export type LehrkraftMe = { id: string; email: string; display_name: string; role: Role };

/** Öğretmen görünümünün girişi. Öğrenci için API 403 döner → `forbidden: true`. */
export function useLehrkraftMe() {
  return useQuery({
    queryKey: ["lehrkraft", "me"],
    queryFn: async (): Promise<{ me: LehrkraftMe | null; forbidden: boolean }> => {
      try {
        return { me: await apiFetch<LehrkraftMe>("/api/lehrkraft/me"), forbidden: false };
      } catch (e) {
        if (e instanceof ApiError && e.status === 403) return { me: null, forbidden: true };
        throw e;
      }
    },
    staleTime: 60_000,
  });
}
