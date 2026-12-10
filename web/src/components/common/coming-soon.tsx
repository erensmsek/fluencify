import { useTranslations } from "next-intl";

import { PageTitle } from "@/components/layout/page-title";

import { StatusPanel } from "./status-panel";

/** "Bald verfügbar" boş durumu (Figma 31:160). */
export function ComingSoon({ title }: { title: string }) {
  const t = useTranslations("platzhalter");
  return (
    <section className="flex flex-col gap-6">
      <PageTitle title={title} subtitle={t("baldVerfuegbar")} />
      <StatusPanel badge={t("badge")} />
    </section>
  );
}
