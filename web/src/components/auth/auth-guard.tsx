"use client";

import { useRouter } from "next/navigation";
import { useEffect } from "react";

import { useCurrentUser } from "@/lib/auth";

/**
 * Oturum geçersizse (API 401 döndüyse) kullanıcıyı giriş sayfasına yönlendirir.
 * Layout'ta {children}'ı SARMAZ, yanına konur: Next.js "instant navigation"
 * doğrulaması layout'un children'ı her zaman doğrudan render etmesini ister.
 * Asıl koruma API'dedir; bu bileşen yalnızca kullanıcı deneyimi içindir.
 */
export function AuthGuard() {
  const { data: user, isPending } = useCurrentUser();
  const router = useRouter();

  useEffect(() => {
    if (!isPending && user === null) {
      // usePathname yerine window.location: dinamik rotalarda Suspense gerektirmez.
      const here = window.location.pathname + window.location.search;
      // Önce çerezi sil: geçersiz bir çerez (ör. veritabanı sıfırlandıktan sonra) kalırsa
      // proxy /login'i tekrar /dashboard'a yönlendirir ve sayfa "Wird geladen …"da takılır.
      fetch("/api/auth/logout", { method: "POST", credentials: "same-origin" })
        .catch(() => undefined)
        .finally(() => router.replace(`/login?next=${encodeURIComponent(here)}`));
    }
  }, [isPending, user, router]);

  return null;
}
