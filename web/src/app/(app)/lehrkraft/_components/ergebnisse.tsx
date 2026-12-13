"use client";

// Öğretmen: ödev sonuç tablosu (P08-T05). Satıra tıklanınca öğrencinin cevapları ve
// KI geri bildirimi salt okunur açılır.
import { CheckCircle2, ChevronDown, XCircle } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { Fragment, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { KiTag } from "@/components/ui/ki-tag";
import { ApiError } from "@/lib/api";
import { cn } from "@/lib/utils";

import {
  beitrittsLink,
  formatDatum,
  useErgebnisDetail,
  useErgebnisse,
  useKlasse,
  type ErgebnisZeile,
  type SchwierigesItem,
} from "../_lib/lehrkraft";
import { HausaufgabeStatusBadge } from "./hausaufgabe-status";
import { LinkTeilen } from "./link-teilen";

export function ErgebnisseView() {
  const t = useTranslations("lehrkraft.ergebnisse");
  const tl = useTranslations("lehrkraft");
  const { id } = useParams<{ id: string }>();
  const { data, isPending, error } = useErgebnisse(id);
  const [offen, setOffen] = useState<string | null>(null);

  if (isPending) return <Loading />;
  if (error) {
    const status = error instanceof ApiError ? error.status : 0;
    return (
      <StatusPanel
        headingLevel="h1"
        title={status === 403 ? tl("keinZugriff.titel") : status === 404 ? t("nichtGefunden") : tl("fehler")}
      />
    );
  }

  const a = data.assignment;
  return (
    <div className="flex flex-col gap-6">
      <Link
        href={`/lehrkraft/klassen/${a.class_id}`}
        className="text-sm font-medium text-primary underline-offset-4 hover:underline"
      >
        ← {t("zurKlasse")}
      </Link>
      <PageTitle
        eyebrow={t("eyebrow")}
        title={a.title}
        subtitle={a.due_at ? t("frist", { datum: formatDatum(a.due_at) ?? "" }) : t("ohneFrist")}
      />
      <div className="grid gap-3 sm:grid-cols-2">
        <Kennzahl label={t("erledigt")} value={`${a.done_count}/${a.member_count}`} />
        <Kennzahl
          label={t("durchschnitt")}
          value={data.average_percent === null ? "–" : `${data.average_percent.toLocaleString("de-DE")} %`}
        />
      </div>
      <HausaufgabeTeilen classId={a.class_id} />
      {data.hardest_items.length > 0 && <SchwierigeItems items={data.hardest_items} />}
      <section aria-labelledby="erg-tabelle" className="flex flex-col gap-3">
        <h2 id="erg-tabelle" className="text-h3">
          {t("tabelle")}
        </h2>
        {data.rows.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t("keineLernenden")}</p>
        ) : (
          <div className="overflow-x-auto rounded-2xl border bg-surface">
            <table className="w-full min-w-[520px] text-sm">
              <thead className="text-left text-muted-foreground">
                <tr className="border-b">
                  <th scope="col" className="px-4 py-3 font-medium">{t("spalte.name")}</th>
                  <th scope="col" className="px-4 py-3 font-medium">{t("spalte.status")}</th>
                  <th scope="col" className="px-4 py-3 font-medium">{t("spalte.ergebnis")}</th>
                  <th scope="col" className="px-4 py-3 font-medium">{t("spalte.abgegeben")}</th>
                </tr>
              </thead>
              <tbody>
                {data.rows.map((r) => (
                  <Fragment key={r.user_id}>
                    <tr className="border-b last:border-b-0">
                      <td className="px-4 py-3">
                        <button
                          type="button"
                          className="inline-flex items-center gap-1.5 font-medium outline-none hover:text-primary focus-visible:ring-3 focus-visible:ring-ring/50"
                          aria-expanded={offen === r.user_id}
                          onClick={() => setOffen(offen === r.user_id ? null : r.user_id)}
                        >
                          <ChevronDown
                            aria-hidden
                            className={cn("size-4 transition-transform", offen === r.user_id && "rotate-180")}
                          />
                          {r.display_name}
                        </button>
                      </td>
                      <td className="px-4 py-3">
                        <HausaufgabeStatusBadge status={r.status} />
                      </td>
                      <td className="px-4 py-3 tabular-nums">
                        <Ergebnis r={r} />
                      </td>
                      <td className="px-4 py-3 text-muted-foreground">{formatDatum(r.submitted_at) ?? "–"}</td>
                    </tr>
                    {offen === r.user_id && (
                      <tr className="border-b bg-subtle last:border-b-0">
                        <td colSpan={4} className="px-4 py-4">
                          <Detail assignmentId={id} userId={r.user_id} />
                        </td>
                      </tr>
                    )}
                  </Fragment>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}

function Kennzahl({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex flex-col gap-1 rounded-2xl border bg-surface p-5">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-h2 tabular-nums">{value}</span>
    </div>
  );
}

/** Hata kodunun okunur açıklaması (bilinmeyen kodlar için genel metin). */
export function kiFehlerText(t: ReturnType<typeof useTranslations>, code: string | null): string {
  const key = `kiFehler.${code ?? "sonst"}`;
  return code && t.has(key) ? t(key) : t("kiFehler.sonst", { code: code ?? "–" });
}

function Ergebnis({ r }: { r: ErgebnisZeile }) {
  const t = useTranslations("lehrkraft.ergebnisse");
  if (r.status === "in_bewertung" && r.ki_score === null) {
    return <span className="text-muted-foreground">{t("kiLaeuft")}</span>;
  }
  if (r.status === "bewertung_fehler") {
    return <span className="text-error">{kiFehlerText(t, r.fehler_code)}</span>;
  }
  if (r.ki_score !== null) {
    return (
      <span className="inline-flex flex-wrap items-center gap-2">
        {t("kiPunkte", { n: r.ki_score })}
        <KiTag label={t("kiEinschaetzung")} />
      </span>
    );
  }
  if (r.raw_score !== null && r.max_score) return <>{t("punkte", { n: r.raw_score, von: r.max_score })}</>;
  return <>–</>;
}

function SchwierigeItems({ items }: { items: SchwierigesItem[] }) {
  const t = useTranslations("lehrkraft.ergebnisse");
  return (
    <section aria-labelledby="erg-schwer" className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
      <h2 id="erg-schwer" className="text-h3">
        {t("schwierigste")}
      </h2>
      <ul className="flex flex-col gap-2 text-sm">
        {items.map((it) => (
          <li key={`${it.task_id}-${it.item_id}`} className="flex flex-wrap items-baseline justify-between gap-2">
            <span className="min-w-0 flex-1">{it.prompt}</span>
            <span className="font-semibold tabular-nums">
              {t("richtigQuote", { rate: it.rate.toLocaleString("de-DE"), n: it.correct, von: it.total })}
            </span>
          </li>
        ))}
      </ul>
    </section>
  );
}

function Detail({ assignmentId, userId }: { assignmentId: string; userId: string }) {
  const t = useTranslations("lehrkraft.ergebnisse");
  const { data, isPending, isError } = useErgebnisDetail(assignmentId, userId);
  if (isPending) return <Loading />;
  if (isError) return <p className="text-sm text-error">{t("detailFehler")}</p>;
  if (data.attempts.length === 0 && !data.submission) {
    return <p className="text-sm text-muted-foreground">{t("nochNichts")}</p>;
  }
  return (
    <div className="flex flex-col gap-4">
      <p className="text-xs text-muted-foreground">{t("nurLesen")}</p>
      {data.attempts.map((att) => (
        <div key={att.id} className="flex flex-col gap-2">
          {data.attempts.length > 1 && (
            <p className="text-label-s text-muted-foreground">{data.titel?.[att.task_id] ?? att.task_id}</p>
          )}
          <ul className="flex flex-col gap-3">
            {att.items.map((it) => {
              const a = data.anzeige?.[att.id]?.[it.item_id];
              const antwort = a ? a.antwort : anzeige(it.response);
              const loesung = a ? a.loesung : anzeige(it.solution);
              return (
                <li key={it.item_id} className="flex items-start gap-2 text-sm">
                  {it.is_correct ? (
                    <CheckCircle2 aria-label={t("richtig")} className="mt-0.5 size-4 shrink-0 text-success" />
                  ) : (
                    <XCircle aria-label={t("falsch")} className="mt-0.5 size-4 shrink-0 text-error" />
                  )}
                  <div className="flex min-w-0 flex-col gap-0.5">
                    {a?.frage && <p className="text-muted-foreground">{a.frage}</p>}
                    <p>
                      {t("antwort")}: <strong>{antwort ?? t("keineAntwort")}</strong>
                      {it.max_points > 1 && (
                        <span className="text-muted-foreground"> · {t("punkte", { n: it.points, von: it.max_points })}</span>
                      )}
                    </p>
                    {!it.is_correct && loesung && (
                      <p className="text-muted-foreground">
                        {t("loesung")}: {loesung}
                      </p>
                    )}
                  </div>
                </li>
              );
            })}
          </ul>
        </div>
      ))}
      {data.submission && (
        <div className="flex flex-col gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <KiTag label={t("kiEinschaetzung")} />
            {data.submission.feedback?.score != null && (
              <span className="font-semibold">{t("kiPunkte", { n: data.submission.feedback.score })}</span>
            )}
          </div>
          {data.submission.feedback?.summary && <p className="text-sm">{data.submission.feedback.summary}</p>}
          {(data.submission.text || data.submission.transcript) && (
            <blockquote className="rounded-lg border bg-surface p-3 font-reading text-sm leading-6 whitespace-pre-line">
              {data.submission.text ?? data.submission.transcript}
            </blockquote>
          )}
          {data.submission.status === "failed" ? (
            <div role="status" className="flex flex-col gap-1 rounded-lg bg-error-subtle p-3 text-sm">
              <p className="font-semibold text-error">{kiFehlerText(t, data.submission.error_code)}</p>
              <p>{t("kiFehlerHinweis")}</p>
            </div>
          ) : (
            !data.submission.feedback && <p className="text-sm text-muted-foreground">{t("kiLaeuft")}</p>
          )}
        </div>
      )}
    </div>
  );
}

/** Sunucu okunur metin vermediyse yedek: metin olduğu gibi, liste ve nesne kısa JSON. */
function anzeige(v: unknown): string | null {
  if (v === null || v === undefined || v === "") return null;
  if (typeof v === "string" || typeof v === "number") return String(v);
  return JSON.stringify(v);
}

/** Ödevi öğrencilerle paylaş: sınıf davet linki (üyeler doğrudan ödev listesine yönlenir). */
function HausaufgabeTeilen({ classId }: { classId: string }) {
  const t = useTranslations("lehrkraft.teilen");
  const { data } = useKlasse(classId);
  if (!data) return null;
  return (
    <section aria-labelledby="ha-teilen" className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
      <h2 id="ha-teilen" className="text-h3">
        {t("hausaufgabenTitel")}
      </h2>
      <LinkTeilen
        link={beitrittsLink(data.join_code)}
        label={t("hausaufgabenLink")}
        hinweis={t("hausaufgabenHinweis")}
        knopf={t("hausaufgabeTeilen")}
      />
    </section>
  );
}
