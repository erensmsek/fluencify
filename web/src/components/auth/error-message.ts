import { ApiError } from "@/lib/api";

type T = (key: "fehler.allgemein" | "fehler.netzwerk") => string;

/** API hatasını kullanıcıya gösterilecek Almanca metne çevirir. */
export function errorMessage(error: unknown, t: T): string | null {
  if (!error) return null;
  if (error instanceof ApiError) {
    if (error.status === 0) return t("fehler.netzwerk");
    if (error.code === "VALIDATION_ERROR") return null; // alan hataları ayrıca gösterilir
    return error.message || t("fehler.allgemein");
  }
  return t("fehler.allgemein");
}

export function fieldErrors(error: unknown): Record<string, string> {
  if (!(error instanceof ApiError)) return {};
  return Object.fromEntries(error.details.map((d) => [d.field, d.message]));
}
