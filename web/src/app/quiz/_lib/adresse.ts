// Telefonların açacağı adres (QR kod, davet linkleri). Saf fonksiyonlar: tarayıcısız test edilir.
//
// Adres sayfanın kendi adresidir (window.location.origin). Öğretmen tahtayı localhost ile açarsa
// telefon o adrese ulaşamaz: arayüz uyarı gösterir. Telefondan test için tahta bilgisayarın IP'si
// ile açılır (Next dev için .env'de ALLOWED_DEV_ORIGINS, P23 §5).

const LOKAL = new Set(["localhost", "127.0.0.1", "0.0.0.0", "::1", "[::1]"]);

export type Basis = { basis: string; nurLokal: boolean };

export function oeffentlicheBasis(origin: string): Basis {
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
