// Öğretmen modülünün web tarafı (P08). Bu klasör A4 akışına ait (P23 §3).
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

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

// ----------------------------------------------------------------------------- sınıflar (P08-T02)

export type Klasse = {
  id: string;
  name: string;
  join_code: string;
  member_count: number;
  created_at: string;
};
export type Mitglied = { user_id: string; display_name: string; email: string; joined_at: string };
export type KlasseDetail = Klasse & { members: Mitglied[] };
export type MeineKlasse = { id: string; name: string; teacher_name: string };

const KLASSEN_KEY = ["lehrkraft", "klassen"] as const;
const klasseKey = (id: string) => ["lehrkraft", "klassen", id] as const;

export function useKlassen() {
  return useQuery({
    queryKey: KLASSEN_KEY,
    queryFn: () => apiFetch<Klasse[]>("/api/lehrkraft/klassen"),
  });
}

export function useKlasse(id: string) {
  return useQuery({
    queryKey: klasseKey(id),
    queryFn: () => apiFetch<KlasseDetail>(`/api/lehrkraft/klassen/${encodeURIComponent(id)}`),
    retry: (count, e) => !(e instanceof ApiError && [403, 404].includes(e.status)) && count < 2,
  });
}

/** Sınıf oluşturma / yeni kod / üye çıkarma: her işlemden sonra liste ve ayrıntı yenilenir. */
export function useKlasseMutation<TArgs>(request: (args: TArgs) => Promise<KlasseDetail | void>) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: request,
    onSuccess: (data) => {
      if (data) qc.setQueryData(klasseKey(data.id), data);
      void qc.invalidateQueries({ queryKey: KLASSEN_KEY });
    },
  });
}

export const klassenApi = {
  create: (name: string) =>
    apiFetch<KlasseDetail>("/api/lehrkraft/klassen", { method: "POST", body: JSON.stringify({ name }) }),
  newCode: (id: string) => apiFetch<KlasseDetail>(`/api/lehrkraft/klassen/${id}/code`, { method: "POST" }),
  removeMember: ({ id, userId }: { id: string; userId: string }) =>
    apiFetch<void>(`/api/lehrkraft/klassen/${id}/mitglieder/${userId}`, { method: "DELETE" }),
};

export function useMeineKlassen() {
  return useQuery({ queryKey: ["klassen", "meine"], queryFn: () => apiFetch<MeineKlasse[]>("/api/klassen") });
}

export function useKlasseBeitreten() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (code: string) =>
      apiFetch<MeineKlasse>("/api/klassen/beitreten", { method: "POST", body: JSON.stringify({ code }) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["klassen", "meine"] }),
  });
}

/** Katılım bağlantısı: öğretmen paylaşır, öğrenci açınca kod hazır gelir. */
export function beitrittsLink(code: string): string {
  const origin = typeof window === "undefined" ? "" : window.location.origin;
  return `${origin}/klassen/beitreten?code=${encodeURIComponent(code)}`;
}
