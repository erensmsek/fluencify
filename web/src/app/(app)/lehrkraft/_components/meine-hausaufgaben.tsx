"use client";

// Öğrenci: "Meine Hausaufgaben" (P08-T04). Kart bileşeni panelde de kullanılabilir:
//   import { MeineHausaufgabenKarte } from "@/app/(app)/lehrkraft/_components/meine-hausaufgaben";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import {
  formatDatum,
  hausaufgabeHref,
  useMeineHausaufgaben,
  useMeineKlassen,
  type MeineHausaufgabe,
} from "../_lib/lehrkraft";
import { HausaufgabeStatusBadge } from "./hausaufgabe-status";
import { LiveQuizKarte } from "./live-quiz-karte";

// Öğrencinin bir şey yapması gerekenler (başarısız değerlendirme de: yeniden denemeli)
const OFFEN: MeineHausaufgabe["status"][] = ["ueberfaellig", "offen", "bewertung_fehler"];

/** /klassen sayfası: ödevler + üyesi olunan sınıflar. */
export function MeineKlassenView() {
  const t = useTranslations("lehrkraft.meine");
  const klassen = useMeineKlassen();
  const aufgaben = useMeineHausaufgaben();

  if (klassen.isPending || aufgaben.isPending) return <Loading />;
  if (klassen.isError || aufgaben.isError) return <StatusPanel headingLevel="h1" title={t("fehler")} />;

  const offen = aufgaben.data.filter((h) => OFFEN.includes(h.status));
  const fertig = aufgaben.data.filter((h) => !OFFEN.includes(h.status));

  return (
    <div className="flex flex-col gap-6">
      <PageTitle title={t("titel")} subtitle={t("untertitel")} />
      <LiveQuizKarte />
      {klassen.data.length === 0 ? (
        <StatusPanel title={t("keineKlasse.titel")} text={t("keineKlasse.text")}>
          <Link href="/klassen/beitreten" className={buttonVariants()}>
            {t("beitreten")}
          </Link>
        </StatusPanel>
      ) : (
        <>
          <HausaufgabenListe titel={t("offen", { n: offen.length })} items={offen} leer={t("nichtsOffen")} />
          {fertig.length > 0 && <HausaufgabenListe titel={t("erledigt", { n: fertig.length })} items={fertig} />}
          <section aria-labelledby="meine-klassen" className="flex flex-col gap-2">
            <h2 id="meine-klassen" className="text-label-s text-muted-foreground">
              {t("klassen")}
            </h2>
            <ul className="flex flex-col gap-1 text-sm">
              {klassen.data.map((k) => (
                <li key={k.id}>
                  {k.name} <span className="text-muted-foreground">· {k.teacher_name}</span>
                </li>
              ))}
            </ul>
            <Link href="/klassen/beitreten" className="text-sm font-medium text-primary underline-offset-4 hover:underline">
              {t("weitereKlasse")}
            </Link>
          </section>
        </>
      )}
    </div>
  );
}

function HausaufgabenListe({ titel, items, leer }: { titel: string; items: MeineHausaufgabe[]; leer?: string }) {
  return (
    <section className="flex flex-col gap-3" aria-label={titel}>
      <h2 className="text-h3">{titel}</h2>
      {items.length === 0 && leer ? (
        <p className="text-sm text-muted-foreground">{leer}</p>
      ) : (
        <ul className="flex flex-col gap-3">
          {items.map((h) => (
            <li key={h.id}>
              <HausaufgabeZeile h={h} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function HausaufgabeZeile({ h }: { h: MeineHausaufgabe }) {
  const t = useTranslations("lehrkraft.meine");
  const th = useTranslations("lehrkraft.hausaufgaben");
  const frist = formatDatum(h.due_at);
  const offen = OFFEN.includes(h.status);
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-2xl border bg-surface p-4">
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <div className="flex flex-wrap items-center gap-2">
          <span className="font-medium">{h.title}</span>
          <HausaufgabeStatusBadge status={h.status} />
        </div>
        <span className="text-sm text-muted-foreground">
          {h.class_name}
          {" · "}
          {h.target.kind === "exam_set" ? th("artPruefungssatz") : th(`modus.${h.mode}`)}
          {" · "}
          {frist ? th("frist", { datum: frist }) : th("ohneFrist")}
        </span>
        {h.status === "in_bewertung" && <span className="text-sm text-muted-foreground">{t("inBewertung")}</span>}
        {h.status === "bewertung_fehler" && (
          <span role="status" className="text-sm text-error">
            {t("bewertungFehler")}
          </span>
        )}
      </div>
      <Link
        href={hausaufgabeHref(h)}
        className={cn(buttonVariants({ variant: offen ? "default" : "outline", size: "sm" }))}
      >
        {offen ? t("starten") : t("nochmal")}
      </Link>
    </div>
  );
}

/** Panel kartı: en yakın açık ödevler (en çok 3). Ödev yoksa hiçbir şey göstermez. */
export function MeineHausaufgabenKarte() {
  const t = useTranslations("lehrkraft.meine");
  const { data } = useMeineHausaufgaben();
  const offen = (data ?? []).filter((h) => OFFEN.includes(h.status));
  if (offen.length === 0) return null;
  return (
    <section aria-labelledby="ha-karte" className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
      <div className="flex items-center justify-between gap-3">
        <h2 id="ha-karte" className="text-h3">
          {t("kartenTitel")}
        </h2>
        <Link href="/klassen" className="text-sm font-medium text-primary underline-offset-4 hover:underline">
          {t("alle")}
        </Link>
      </div>
      <ul className="flex flex-col gap-2">
        {offen.slice(0, 3).map((h) => (
          <li key={h.id}>
            <HausaufgabeZeile h={h} />
          </li>
        ))}
      </ul>
    </section>
  );
}
