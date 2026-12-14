// FastAPI ile konuşan küçük istemci. Hatalar {"error": {"code", "message"}} biçimindedir.

export type FieldError = { field: string; message: string };

export class ApiError extends Error {
  constructor(
    public status: number,
    public code: string,
    message: string,
    public details: FieldError[] = [],
  ) {
    super(message);
  }
}

export async function apiFetch<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      ...init,
      credentials: "same-origin",
      headers: { "Content-Type": "application/json", ...init.headers },
    });
  } catch {
    throw new ApiError(0, "NETWORK_ERROR", "");
  }

  if (res.status === 204) return undefined as T;
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const err = body?.error;
    throw new ApiError(
      res.status,
      err?.code ?? "UNKNOWN",
      err?.message ?? "",
      err?.details ?? [],
    );
  }
  return body as T;
}

/** Dosya yükleme (multipart). Content-Type'ı tarayıcı sınır (boundary) ile kendisi yazar. */
export async function apiUpload<T>(path: string, form: FormData): Promise<T> {
  let res: Response;
  try {
    res = await fetch(path, {
      method: "POST",
      body: form,
      credentials: "same-origin",
    });
  } catch {
    throw new ApiError(0, "NETWORK_ERROR", "");
  }
  const body = await res.json().catch(() => null);
  if (!res.ok) {
    const err = body?.error;
    throw new ApiError(
      res.status,
      err?.code ?? "UNKNOWN",
      err?.message ?? "",
      err?.details ?? [],
    );
  }
  return body as T;
}

export type Role = "lernende" | "lehrkraft" | "admin";

/** Hazırlanılan TestDaF sürümü (P16-T02). */
export type ExamFormat = "digital" | "papier";

export type User = {
  id: string;
  email: string;
  display_name: string;
  role: Role;
  target_tdn: number | null;
  /** Bölüm bazında hedef (P06-T07), ör. { schreiben: 5 }. */
  target_tdn_by_skill: Partial<Record<string, number>> | null;
  exam_date: string | null;
  self_level: string | null;
  exam_format: ExamFormat;
  created_at: string;
};

export type ProfileUpdate = Partial<
  Pick<User, "display_name" | "target_tdn" | "target_tdn_by_skill" | "exam_date" | "self_level" | "exam_format">
>;
