"use client";

import { RotateCcw } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useEffect } from "react";

import { StatusPanel } from "@/components/common/status-panel";
import { SimpleShell } from "@/components/layout/simple-shell";
import { Button, buttonVariants } from "@/components/ui/button";

/** Beklenmeyen hata sayfası (Figma'da yok; P17-T04): "Leerer Zustand" kalıbıyla. */
export default function ErrorPage({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  const t = useTranslations("fehlerseite.fehler");
  useEffect(() => {
    console.error(error);
  }, [error]);
  return (
    <SimpleShell>
      <StatusPanel headingLevel="h1" badge={t("badge")} title={<span className="text-h1">{t("titel")}</span>} text={t("text")}>
        <Button size="lg" onClick={reset}>
          <RotateCcw />
          {t("nochmal")}
        </Button>
        <Link href="/" className={buttonVariants({ size: "lg", variant: "outline" })}>
          {t("start")}
        </Link>
      </StatusPanel>
    </SimpleShell>
  );
}
