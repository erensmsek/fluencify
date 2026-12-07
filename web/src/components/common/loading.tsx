import { useTranslations } from "next-intl";

export function Loading() {
  const t = useTranslations("allgemein");
  return <p className="py-8 text-center text-sm text-muted-foreground">{t("laden")}</p>;
}
