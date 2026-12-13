import Link from "next/link";
import { useTranslations } from "next-intl";

import { StatusPanel } from "@/components/common/status-panel";
import { SimpleShell } from "@/components/layout/simple-shell";
import { buttonVariants } from "@/components/ui/button";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("nichtGefunden");

/** 404 (Figma'da yok; P17-T04): "Leerer Zustand" kalıbıyla. */
export default function NotFound() {
  const t = useTranslations("fehlerseite.nichtGefunden");
  return (
    <SimpleShell>
      <StatusPanel headingLevel="h1" badge={t("badge")} title={<span className="text-h1">{t("titel")}</span>} text={t("text")}>
        <Link href="/" className={buttonVariants({ size: "lg" })}>
          {t("start")}
        </Link>
        <Link href="/ueben" className={buttonVariants({ size: "lg", variant: "outline" })}>
          {t("ueben")}
        </Link>
      </StatusPanel>
    </SimpleShell>
  );
}
