"use client";

// Görev ekranlarının ortak parçaları: alıştırma (task-view) ve yazma ekranı (writing-task) kullanır.

import { ChevronLeft, Timer } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import type { ReactNode } from "react";

import { AudioPlayer } from "@/components/audio/audio-player";
import { TranscriptPanel } from "@/components/audio/transcript-panel";
import { LevelBadge } from "@/components/ui/level-badge";
import { TaskTypeBadge } from "@/components/ui/skill";
import type { Stimulus, TaskPublic } from "@/lib/tasks";

import { StrategySheet } from "./strategy-sheet";

export function BackLink() {
  const t = useTranslations("aufgabe");
  return (
    <Link
      href="/ueben"
      className="inline-flex w-fit items-center gap-1 rounded-sm text-sm text-muted-foreground outline-none hover:text-foreground focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <ChevronLeft className="size-4" />
      {t("zurueck")}
    </Link>
  );
}

/** Geri bağlantısı, rozetler, başlık, strateji kartı ve görev yönergesi. */
export function TaskHeader({
  task,
  children,
  inExam = false,
}: {
  task: TaskPublic;
  children?: ReactNode;
  /** Sınav oturumu (P06): geri bağlantısı ve strateji paneli gösterilmez. */
  inExam?: boolean;
}) {
  const tf = useTranslations("fertigkeiten");
  return (
    <header className="flex flex-col gap-6">
      {!inExam && <BackLink />}
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="flex min-w-0 flex-col gap-2">
          <div className="flex flex-wrap items-center gap-1.5">
            <TaskTypeBadge skill={task.skill} code={task.task_type} />
            <span className="rounded-md border px-2 py-0.5 text-xs leading-[18px] font-medium text-muted-foreground">
              {tf(task.skill)}
            </span>
            <LevelBadge level={task.level} />
          </div>
          <h1 className="font-heading text-[1.75rem] leading-tight font-bold tracking-[-0.8px] md:text-[2.125rem]">
            {task.title}
          </h1>
          {task.task_type_name && <p className="text-[15px] text-muted-foreground">{task.task_type_name}</p>}
        </div>
        {task.strategy_id && !inExam && <StrategySheet strategyId={task.strategy_id} />}
      </div>
      <div className="flex flex-col gap-2.5 rounded-xl bg-subtle px-5 py-4">
        <p className="text-[15px] leading-[23px] whitespace-pre-line">{task.instructions}</p>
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
    <p className="inline-flex items-center gap-1.5 text-[13px] text-muted-foreground">
      <Timer className="size-3.5" />
      {work_seconds != null
        ? t("zeit", { n: Math.round(work_seconds / 60) })
        : t("vorbereitung", { prep: prep_seconds ?? 0, answer: answer_seconds ?? 0 })}
    </p>
  );
}

/**
 * Uyaran (metin, görsel, grafik, ses). `audio` verilirse ses için varsayılan alıştırma
 * oynatıcısının yerine o gösterilir (ör. sınav modundaki oynatıcı).
 */
export function StimulusView({
  stimulus,
  taskId,
  audio,
}: {
  stimulus: Stimulus;
  taskId?: string;
  audio?: ReactNode;
}) {
  const visual = (stimulus.kind === "image" || stimulus.kind === "chart") && stimulus.src;
  return (
    <article className="flex flex-col gap-3.5 rounded-2xl border bg-surface px-5 pt-6 pb-7 md:px-7">
      {stimulus.title && <h2 className="font-reading text-[21px] leading-snug font-semibold">{stimulus.title}</h2>}
      {visual && (
        // Görseller ve grafikler content/media'dan gelir (P03); boyutları bilinmediği için next/image kullanılmıyor.
        // eslint-disable-next-line @next/next/no-img-element
        <img src={stimulus.src!} alt={stimulus.alt ?? ""} className="max-w-full rounded-lg" />
      )}
      {stimulus.kind === "chart" && !stimulus.src && stimulus.data != null && <ChartData data={stimulus.data} />}
      {/* Grafik görseli varken veri isteğe bağlı tablo olarak da açılabilir (ekran okuyucu, yakınlaştırma). */}
      {stimulus.kind === "chart" && stimulus.src && stimulus.data != null && <ChartDataDetails data={stimulus.data} />}
      {stimulus.kind === "audio" &&
        stimulus.src &&
        (audio ?? (
          <AudioPlayer
            mode="practice"
            src={stimulus.src}
            label={stimulus.title}
            renderTranscript={taskId ? () => <TranscriptPanel taskId={taskId} stimulusId={stimulus.id} /> : undefined}
          />
        ))}
      {stimulus.body && <div className="font-reading text-base leading-7 whitespace-pre-line">{stimulus.body}</div>}
    </article>
  );
}

function ChartDataDetails({ data }: { data: unknown }) {
  const t = useTranslations("aufgabe");
  return (
    <details className="group rounded-lg border px-3 py-2 text-sm">
      <summary className="cursor-pointer font-medium text-muted-foreground outline-none select-none focus-visible:ring-3 focus-visible:ring-ring/50">
        {t("datenAlsTabelle")}
      </summary>
      <div className="pt-2">
        <ChartData data={data} />
      </div>
    </details>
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
