"use client";

import { usePathname, useRouter } from "next/navigation";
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
  const pathname = usePathname();

  useEffect(() => {
    if (!isPending && user === null) {
      router.replace(`/login?next=${encodeURIComponent(pathname)}`);
    }
  }, [isPending, user, router, pathname]);

  return null;
}
