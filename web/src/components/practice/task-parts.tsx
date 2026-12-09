"use client";

// Görev ekranlarının ortak parçaları: alıştırma (task-view) ve yazma ekranı (writing-task) kullanır.

import { ArrowLeft, Clock } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { Badge } from "@/components/ui/badge";
import type { Stimulus, TaskPublic } from "@/lib/tasks";

import { StrategySheet } from "./strategy-sheet";

export function BackLink() {
  const t = useTranslations("aufgabe");
  return (
    <Link href="/ueben" className="inline-flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground">
      <ArrowLeft className="size-4" />
      {t("zurueck")}
    </Link>
  );
}

/** Geri bağlantısı, rozetler, başlık, strateji kartı ve görev yönergesi. */
export function TaskHeader({ task, children }: { task: TaskPublic; children?: ReactNode }) {
  const tf = useTranslations("fertigkeiten");
  return (
    <header className="flex flex-col gap-3">
      <BackLink />
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex flex-col gap-1.5">
          <div className="flex flex-wrap items-center gap-1.5">
            <Badge variant="secondary">{task.task_type}</Badge>
            <Badge variant="outline">{tf(task.skill)}</Badge>
            <Badge variant="outline">{task.level}</Badge>
          </div>
          <h1 className="text-2xl font-semibold tracking-tight">{task.title}</h1>
          {task.task_type_name && <p className="text-sm text-muted-foreground">{task.task_type_name}</p>}
        </div>
        {task.strategy_id && <StrategySheet strategyId={task.strategy_id} />}
      </div>
      <div className="rounded-xl bg-muted/60 p-4">
        <p className="whitespace-pre-line">{task.instructions}</p>
        <TimingLine task={task} />
        {children}
      </div>
    </header>
  );
}

function TimingLine({ task }: { task: TaskPublic }) {
  const t = useTranslations("aufgabe");
  const { work_seconds, prep_seconds, answer_seconds } = task.timing;
  if (work_seconds == null && prep_seconds == null) return null;
  return (
    <p className="mt-2 inline-flex items-center gap-1 text-sm text-muted-foreground">
      <Clock className="size-3.5" />
      {work_seconds != null
        ? t("zeit", { n: Math.round(work_seconds / 60) })
        : t("vorbereitung", { prep: prep_seconds ?? 0, answer: answer_seconds ?? 0 })}
    </p>
  );
}

export function StimulusView({ stimulus }: { stimulus: Stimulus }) {
  const visual = (stimulus.kind === "image" || stimulus.kind === "chart") && stimulus.src;
  return (
    <article className="flex flex-col gap-2 rounded-xl border bg-card p-4">
      {stimulus.title && <h2 className="font-semibold">{stimulus.title}</h2>}
      {visual && (
        // Görseller ve grafikler content/media'dan gelir (P03); boyutları bilinmediği için next/image kullanılmıyor.
        // eslint-disable-next-line @next/next/no-img-element
        <img src={stimulus.src!} alt={stimulus.alt ?? ""} className="max-w-full rounded-lg" />
      )}
      {stimulus.kind === "chart" && !stimulus.src && stimulus.data != null && <ChartData data={stimulus.data} />}
      {stimulus.kind === "audio" && stimulus.src && <audio controls src={stimulus.src} className="w-full" />}
      {stimulus.body && <div className="leading-relaxed whitespace-pre-line">{stimulus.body}</div>}
    </article>
  );
}

/**
 * Grafik görseli (PNG, P03-T06) henüz yoksa veriyi tablo olarak gösterir.
 * Beklenen biçim: satır nesnelerinden oluşan liste, ör. `[{Jahr: 2020, Anteil: 12}, …]`.
 */
function ChartData({ data }: { data: unknown }) {
  const rows = Array.isArray(data)
    ? data.filter((r): r is Record<string, unknown> => !!r && typeof r === "object" && !Array.isArray(r))
    : [];
  if (rows.length === 0) return null;
  // JSONB anahtar sırasını korumaz: etiket (metin) sütunları önce, sayı sütunları sonra.
  const isNumeric = (c: string) => rows.every((r) => r[c] == null || typeof r[c] === "number");
  const cols = [...new Set(rows.flatMap((r) => Object.keys(r)))].sort(
    (a, b) => Number(isNumeric(a)) - Number(isNumeric(b)),
  );
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b text-left">
            {cols.map((c) => (
              <th key={c} className="px-2 py-1 font-medium">
                {c}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-b last:border-0">
              {cols.map((c) => (
                <td key={c} className="px-2 py-1 tabular-nums">
                  {r[c] == null ? "" : typeof r[c] === "number" ? (r[c] as number).toLocaleString("de-DE") : String(r[c])}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
