"use client";

import { ArrowRight, Clock } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { buttonVariants } from "@/components/ui/button";
import { TaskTypeBadge } from "@/components/ui/skill";
import { TdnBadge } from "@/components/ui/tdn-badge";
import { useCurrentUser } from "@/lib/auth";
import { practiceHref } from "@/lib/exam-core";
import { hasProgress, useProgress, type ProgressSummary } from "@/lib/progress";
import { studyTime } from "@/lib/progress-core";

import { GoalPanel } from "./goal-panel";
import { ProgressChart } from "./progress-chart";
import { SkillCards } from "./skill-cards";

/**
 * Fortschritt (P06-T06): beceri kartları, günlük tahmini puan grafiği, "Ihre Schwerpunkte"
 * (en zayıf görev tipleri → alıştırma), sık hata kategorileri, simülasyon geçmişi, çalışma süresi.
 * Veri yoksa yönlendirici boş durum.
 */
export function ProgressView() {
  const t = useTranslations("fortschritt");
  const progress = useProgress(30);
  const { data: user } = useCurrentUser();
  if (progress.isPending || !user) return <Loading />;
  if (progress.isError) return <StatusPanel title={t("ladefehler")} />;
  const p = progress.data;
  return (
    <div className="flex flex-col gap-8">
      <PageTitle title={t("titel")} subtitle={t("untertitel", { tage: p.days })} />
      <GoalPanel user={user} skills={p.skills} />
      {hasProgress(p) ? <Panel p={p} /> : <EmptyState />}
    </div>
  );
}

function Panel({ p }: { p: ProgressSummary }) {
  const t = useTranslations("fortschritt");
  const time = studyTime(p.study_seconds_window);
  return (
    <>
      <SkillCards skills={p.skills} href={(s) => `/ueben?fertigkeit=${s}`} />
      <p className="-mt-4 inline-flex items-center gap-1.5 text-sm text-muted-foreground">
        <Clock aria-hidden className="size-4" />
        {t("lernzeit", { h: time.hours, m: time.minutes, tage: p.days })}
      </p>
      <Section id="verlauf" title={t("verlauf.titel")} hint={t("verlauf.hinweis")}>
        <ProgressChart series={p.series} />
      </Section>
      <div className="grid gap-8 lg:grid-cols-2">
        <Section id="schwerpunkte" title={t("schwerpunkte.titel")} hint={t("schwerpunkte.hinweis")}>
          {p.weak_task_types.length === 0 ? (
            <p className="text-sm text-muted-foreground">{t("schwerpunkte.leer")}</p>
          ) : (
            <ul className="flex flex-col gap-2">
              {p.weak_task_types.map((x) => (
                <li key={x.task_type}>
                  <Link
                    href={practiceHref(x.skill, x.task_type)}
                    className="flex items-center gap-3 rounded-xl border bg-surface px-4 py-3 transition-colors hover:border-primary"
                  >
                    <TaskTypeBadge skill={x.skill} code={x.task_type} />
                    <span className="min-w-0 flex-1">
                      <span className="block truncate font-medium">{x.task_type_name ?? x.task_type}</span>
                      <span className="text-sm text-muted-foreground">
                        {t("schwerpunkte.richtig", {
                          p: Math.round(x.ratio * 100),
                          count: x.count,
                        })}
                      </span>
                    </span>
                    <span className="inline-flex items-center gap-1 text-sm font-medium text-primary">
                      {t("schwerpunkte.ueben")}
                      <ArrowRight aria-hidden className="size-4" />
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}
        </Section>
        <Section id="fehler" title={t("fehler.titel")} hint={t("fehler.hinweis")}>
          <ErrorCategories items={p.error_categories} />
        </Section>
      </div>
      <Section id="simulationen" title={t("simulationen.titel")}>
        <Simulations items={p.simulations} />
      </Section>
    </>
  );
}

function Section({ id, title, hint, children }: { id: string; title: string; hint?: string; children: ReactNode }) {
  return (
    <section aria-labelledby={id} className="flex min-w-0 flex-col gap-3">
      <div className="flex flex-col gap-1">
        <h2 id={id} className="text-h3">
          {title}
        </h2>
        {hint && <p className="text-sm text-muted-foreground">{hint}</p>}
      </div>
      {children}
    </section>
  );
}

function ErrorCategories({ items }: { items: ProgressSummary["error_categories"] }) {
  const t = useTranslations("fortschritt.fehler");
  const tf = useTranslations("fertigkeiten");
  if (items.length === 0) return <p className="text-sm text-muted-foreground">{t("leer")}</p>;
  const label = (c: string) => (t.has(`kategorien.${c}`) ? t(`kategorien.${c}`) : c);
  return (
    <div className="flex flex-col gap-4">
      {["schreiben", "sprechen"].map((skill) => {
        const rows = items.filter((x) => x.skill === skill);
        if (rows.length === 0) return null;
        const max = Math.max(...rows.map((r) => r.count));
        return (
          <div key={skill} className="flex flex-col gap-2">
            <h3 className="text-sm font-semibold">{tf(skill)}</h3>
            <ul className="flex flex-col gap-1.5">
              {rows.map((r) => (
                <li key={r.category} className="grid grid-cols-[8rem_1fr_auto] items-center gap-3 text-sm">
                  <span>{label(r.category)}</span>
                  <span aria-hidden className="h-2 overflow-hidden rounded-full bg-subtle">
                    <span
                      className="block h-full rounded-full bg-primary"
                      style={{ width: `${(r.count / max) * 100}%` }}
                    />
                  </span>
                  <span className="tabular-nums">{t("anzahl", { n: r.count })}</span>
                </li>
              ))}
            </ul>
          </div>
        );
      })}
    </div>
  );
}

function Simulations({ items }: { items: ProgressSummary["simulations"] }) {
  const t = useTranslations("fortschritt.simulationen");
  if (items.length === 0)
    return (
      <div className="flex flex-col items-start gap-3">
        <p className="text-sm text-muted-foreground">{t("leer")}</p>
        <Link href="/pruefung" className={buttonVariants({ variant: "outline" })}>
          {t("starten")}
        </Link>
      </div>
    );
  return (
    <div className="overflow-x-auto rounded-2xl border bg-surface">
      <table className="w-full text-sm">
        <thead className="bg-subtle text-left">
          <tr>
            <th className="px-4 py-2 font-medium">{t("datum")}</th>
            <th className="px-4 py-2 font-medium">{t("pruefung")}</th>
            <th className="px-4 py-2 text-right font-medium">{t("punkte")}</th>
            <th className="px-4 py-2 font-medium">{t("tdn")}</th>
          </tr>
        </thead>
        <tbody>
          {items.map((s) => (
            <tr key={s.id} className="border-t">
              <td className="px-4 py-2 whitespace-nowrap tabular-nums">
                {new Date(s.finished_at).toLocaleDateString("de-DE")}
              </td>
              <td className="px-4 py-2">
                <Link href={`/pruefung/${s.id}`} className="text-primary underline">
                  {s.title}
                </Link>
              </td>
              <td className="px-4 py-2 text-right whitespace-nowrap tabular-nums">
                {s.scaled !== null ? `${s.scaled} / 20` : `${s.raw_score} / ${s.max_score}`}
              </td>
              <td className="px-4 py-2">
                <TdnBadge band={s.tdn} />
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function EmptyState() {
  const t = useTranslations("fortschritt.leer");
  return (
    <section className="flex flex-col gap-5 rounded-[20px] border bg-surface px-6 py-8 md:px-10">
      <div className="flex flex-col gap-2">
        <h2 className="text-h2">{t("titel")}</h2>
        <p className="text-muted-foreground">{t("text")}</p>
      </div>
      <ol className="flex flex-col gap-3">
        {(["schritt1", "schritt2", "schritt3"] as const).map((k, i) => (
          <li key={k} className="flex items-start gap-3">
            <span className="inline-flex size-7 shrink-0 items-center justify-center rounded-full bg-primary-subtle text-sm font-semibold text-primary">
              {i + 1}
            </span>
            <span className="pt-0.5">{t(k)}</span>
          </li>
        ))}
      </ol>
      <Link href="/ueben?fertigkeit=lesen" className={buttonVariants({ size: "lg", className: "self-start" })}>
        {t("aktion")}
        <ArrowRight />
      </Link>
    </section>
  );
}
