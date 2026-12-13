// Öğretmen modülünün web tarafı (P08). Bu klasör A4 akışına ait (P23 §3).
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { ApiError, apiFetch, type Role } from "@/lib/api";
import type { AttemptResult } from "@/lib/tasks";
import type { Submission } from "@/lib/writing";
import { klassenBeitrittUrl, oeffentlicheBasis } from "@/app/quiz/_lib/adresse";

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

export type OffenesQuiz = { pin: string; title: string; state: string; class_name: string | null };

/** Öğrenci: kendi sınıflarındaki açık canlı quizler (PIN hazır katılım). 10 sn'de bir tazelenir. */
export function useOffeneQuizze() {
  return useQuery({
    queryKey: ["klassen", "live-quiz"],
    queryFn: () => apiFetch<OffenesQuiz[]>("/api/klassen/live-quiz"),
    refetchInterval: 10_000,
  });
}

export function useMeineKlassen(enabled = true) {
  return useQuery({
    queryKey: ["klassen", "meine"],
    queryFn: () => apiFetch<MeineKlasse[]>("/api/klassen"),
    enabled,
    staleTime: 60_000,
  });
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
/** Sınıf davet linki. Telefonların ulaştığı adresle (NEXT_PUBLIC_QUIZ_BASE_URL, yoksa sayfa adresi). */
export function beitrittsLink(code: string): string {
  const origin = typeof window === "undefined" ? "" : window.location.origin;
  return klassenBeitrittUrl(oeffentlicheBasis(process.env.NEXT_PUBLIC_QUIZ_BASE_URL, origin).basis, code);
}

// ----------------------------------------------------------------------------- ödevler (P08-T03/T04)

export type HausaufgabeStatus =
  | "offen"
  | "ueberfaellig"
  | "erledigt"
  | "verspaetet"
  | "in_bewertung" // yazma/konuşma: teslim edildi, KI değerlendirmesi sürüyor
  | "bewertung_fehler"; // KI değerlendirmesi başarısız (ör. anahtar yok) → fehler_code
export type HausaufgabeZiel = {
  kind: "task" | "exam_set";
  id: string;
  title: string;
  skill: string | null;
  task_type: string | null;
  level: string | null;
};
export type Hausaufgabe = {
  id: string;
  class_id: string;
  title: string;
  target: HausaufgabeZiel;
  mode: "practice" | "exam";
  starts_at: string;
  due_at: string | null;
  created_at: string;
  done_count: number;
  member_count: number;
};
export type MeineHausaufgabe = {
  id: string;
  title: string;
  class_name: string;
  target: HausaufgabeZiel;
  mode: "practice" | "exam";
  due_at: string | null;
  status: HausaufgabeStatus;
  submitted_at: string | null;
  fehler_code: string | null;
};
export type HausaufgabeIn = {
  task_id?: string;
  exam_set_id?: string;
  mode: "practice" | "exam";
  title?: string;
  due_at?: string;
};

const hausaufgabenKey = (classId: string) => ["lehrkraft", "hausaufgaben", classId] as const;
export const MEINE_HAUSAUFGABEN_KEY = ["hausaufgaben", "meine"] as const;

export function useHausaufgaben(classId: string) {
  return useQuery({
    queryKey: hausaufgabenKey(classId),
    queryFn: () => apiFetch<Hausaufgabe[]>(`/api/lehrkraft/klassen/${classId}/hausaufgaben`),
  });
}

export function useHausaufgabeZuweisen(classId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (body: HausaufgabeIn) =>
      apiFetch<Hausaufgabe>(`/api/lehrkraft/klassen/${classId}/hausaufgaben`, {
        method: "POST",
        body: JSON.stringify(body),
      }),
    onSuccess: () => qc.invalidateQueries({ queryKey: hausaufgabenKey(classId) }),
  });
}

export function useHausaufgabeLoeschen(classId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => apiFetch<void>(`/api/lehrkraft/hausaufgaben/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: hausaufgabenKey(classId) }),
  });
}

/** Öğrencinin ödevleri. Durum sunucuda, teslimlere bakılarak hesaplanır (pencereye dönünce yenilenir). */
export function useMeineHausaufgaben(enabled = true) {
  return useQuery({
    queryKey: MEINE_HAUSAUFGABEN_KEY,
    queryFn: () => apiFetch<MeineHausaufgabe[]>("/api/hausaufgaben"),
    enabled,
    refetchOnWindowFocus: true,
  });
}

/** Ödevin açılacağı sayfa: görev doğru modda, sınav seti sınav simülasyonu sayfasında. */
export function hausaufgabeHref(h: { target: HausaufgabeZiel; mode: "practice" | "exam" }): string {
  if (h.target.kind === "exam_set") return "/pruefung";
  const base = `/aufgabe/${encodeURIComponent(h.target.id)}`;
  return h.mode === "exam" ? `${base}?modus=pruefung` : base;
}

export function formatDatum(iso: string | null): string | null {
  if (!iso) return null;
  return new Intl.DateTimeFormat("de-DE", { dateStyle: "medium", timeStyle: "short" }).format(new Date(iso));
}

// ----------------------------------------------------------------------------- sonuçlar (P08-T05)

export type ErgebnisZeile = {
  user_id: string;
  display_name: string;
  status: HausaufgabeStatus;
  submitted_at: string | null;
  raw_score: number | null;
  max_score: number | null;
  ki_score: number | null;
  percent: number | null;
  fehler_code: string | null;
};
export type SchwierigesItem = { task_id: string; item_id: string; prompt: string; correct: number; total: number; rate: number };
export type ErgebnisUebersicht = {
  assignment: Hausaufgabe;
  rows: ErgebnisZeile[];
  average_percent: number | null;
  hardest_items: SchwierigesItem[];
};
export type ErgebnisDetail = {
  user_id: string;
  display_name: string;
  status: HausaufgabeStatus;
  submitted_at: string | null;
  attempts: AttemptResult[];
  submission: Submission | null;
  /** attempt_id → item_id → okunur soru/cevap/çözüm (sunucuda görev metnine çevrilmiş) */
  anzeige: Record<string, Record<string, { frage: string; antwort: string | null; loesung: string | null }>>;
  titel: Record<string, string>;
};

export function useErgebnisse(assignmentId: string) {
  return useQuery({
    queryKey: ["lehrkraft", "ergebnisse", assignmentId],
    queryFn: () => apiFetch<ErgebnisUebersicht>(`/api/lehrkraft/hausaufgaben/${assignmentId}/ergebnisse`),
    retry: (count, e) => !(e instanceof ApiError && [403, 404].includes(e.status)) && count < 2,
  });
}

export function useErgebnisDetail(assignmentId: string, userId: string | null) {
  return useQuery({
    queryKey: ["lehrkraft", "ergebnisse", assignmentId, userId],
    queryFn: () => apiFetch<ErgebnisDetail>(`/api/lehrkraft/hausaufgaben/${assignmentId}/ergebnisse/${userId}`),
    enabled: userId !== null,
  });
}
