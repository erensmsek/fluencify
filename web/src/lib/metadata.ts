import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

type TitleKey =
  | "ueben"
  | "aufgabe"
  | "pruefung"
  | "fortschritt"
  | "profil"
  | "dashboard"
  | "login"
  | "register"
  | "nichtGefunden";

/** Sayfa başlığını de.json'daki `meta.<key>` anahtarından üretir. */
export function titleMetadata(key: TitleKey) {
  return async function generateMetadata(): Promise<Metadata> {
    const t = await getTranslations("meta");
    return { title: t(key) };
  };
}
