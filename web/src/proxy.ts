import { NextResponse, type NextRequest } from "next/server";

// API'deki ayarla aynı olmalı (api/app/core/config.py → cookie_name).
const AUTH_COOKIE = "fluencify_token";

const PROTECTED = ["/dashboard", "/ueben", "/aufgabe", "/pruefung", "/fortschritt", "/profil"];
const AUTH_PAGES = ["/login", "/register"];

/**
 * İyimser kontrol: yalnızca çerezin varlığına bakar. Asıl doğrulama API'de yapılır;
 * çerez geçersizse sayfa /api/auth/me'den 401 alır ve kullanıcıyı /login'e gönderir.
 */
export function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  const hasToken = request.cookies.has(AUTH_COOKIE);
  const matches = (paths: string[]) =>
    paths.some((p) => pathname === p || pathname.startsWith(`${p}/`));

  if (!hasToken && matches(PROTECTED)) {
    const url = new URL("/login", request.url);
    url.searchParams.set("next", pathname + search);
    return NextResponse.redirect(url);
  }
  if (hasToken && matches(AUTH_PAGES)) {
    return NextResponse.redirect(new URL("/dashboard", request.url));
  }
  return NextResponse.next();
}

export const config = {
  matcher: ["/((?!api|_next/static|_next/image|favicon.ico|.*\\..*).*)"],
};
