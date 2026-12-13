"use client";

import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";

import { useLehrkraftMe } from "../_lib/lehrkraft";

/** "Meine Klassen" (P08). T01: erişim kontrolü ve boş durum; sınıf listesi T02'de gelir. */
export function LehrkraftView() {
  const t = useTranslations("lehrkraft");
  const { data, isPending, isError } = useLehrkraftMe();

  if (isPending) return <Loading />;
  if (isError) return <StatusPanel headingLevel="h1" title={t("fehler")} />;
  if (data.forbidden || !data.me) {
    return <StatusPanel headingLevel="h1" title={t("keinZugriff.titel")} text={t("keinZugriff.text")} />;
  }

  return (
    <div className="flex flex-col gap-6">
      <PageTitle eyebrow={t("eyebrow")} title={t("titel")} subtitle={t("untertitel", { name: data.me.display_name })} />
      <StatusPanel title={t("leer.titel")} text={t("leer.text")} />
    </div>
  );
}
