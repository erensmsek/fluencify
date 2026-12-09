import { Loader2 } from "lucide-react";
import { useTranslations } from "next-intl";

/** Yükleniyor durumu: Tinte dönen ikon + metin (Figma'da yok; P17-T04, aynı dille). */
export function Loading() {
  const t = useTranslations("allgemein");
  return (
    <p role="status" className="flex items-center justify-center gap-2 py-12 text-sm text-muted-foreground">
      <Loader2 aria-hidden className="size-4 animate-spin text-primary" />
      {t("laden")}
    </p>
  );
}
