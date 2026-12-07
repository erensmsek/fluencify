import { getRequestConfig } from "next-intl/server";

// Arayüz şimdilik yalnızca Almanca. Yeni dil eklenirse burası ve messages/ klasörü genişletilir.
export const LOCALE = "de";

export default getRequestConfig(async () => ({
  locale: LOCALE,
  messages: (await import(`../../messages/${LOCALE}.json`)).default,
  timeZone: "Europe/Berlin",
}));
