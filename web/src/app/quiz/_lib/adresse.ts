// Telefonların açacağı adres (QR kod, davet linkleri). Saf fonksiyonlar: tarayıcısız test edilir.
//
// Öğretmen tahtayı http://localhost:3000 ile açarsa telefon o adrese ulaşamaz. Bu yüzden
// NEXT_PUBLIC_QUIZ_BASE_URL tanımlıysa (ör. http://192.168.1.20:3000) o kullanılır; yoksa sayfanın
// kendi adresi. Tanımsızken adres localhost ise arayüz uyarı gösterir.

const LOKAL = new Set(["localhost", "127.0.0.1", "0.0.0.0", "::1", "[::1]"]);

export type Basis = { basis: string; nurLokal: boolean };

export function oeffentlicheBasis(env: string | undefined, origin: string): Basis {
  const konfig = (env ?? "").trim().replace(/\/+$/, "");
  if (konfig) return { basis: konfig, nurLokal: false };
  let host = "";
  try {
    host = new URL(origin).hostname;
  } catch {
    // geçersiz origin: uyarı gösterilmez, adres olduğu gibi kullanılır
  }
  return { basis: origin.replace(/\/+$/, ""), nurLokal: LOKAL.has(host) };
}

/** QR kodun taşıdığı adres: telefon PIN sormadan doğrudan "Spielname" adımına gelir. */
export function quizBeitrittUrl(basis: string, pin: string): string {
  return `${basis}/quiz?pin=${encodeURIComponent(pin)}`;
}

/** Sınıf davet linki: katılım sayfası, kod hazır. */
export function klassenBeitrittUrl(basis: string, code: string): string {
  return `${basis}/klassen/beitreten?code=${encodeURIComponent(code)}`;
}
