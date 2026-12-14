"use client";

import { useMutation, useQueryClient } from "@tanstack/react-query";
import { Check, Clock, FileText, TriangleAlert } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useRef, useState } from "react";

import { initialValue } from "@/components/items/item-view";
import { StimulusView, TaskHeader } from "@/components/practice/task-parts";
import { layoutEntry } from "@/components/tasks/registry";
import { Button } from "@/components/ui/button";
import { apiFetch } from "@/lib/api";
import { clockOffset, formatCountdown, isWarning, secondsLeft } from "@/lib/exam-core";
import type { ExamSession, PapierState } from "@/lib/exams";
import { cn } from "@/lib/utils";

import { answerLabel, openTransfers } from "./papier-core";

const AUTOSAVE_MS = 1500;

type Responses = Record<string, unknown>;

function usePapierAction<T>(sessionId: string, path: string) {
  const qc = useQueryClient();
  const key = ["exam-session", sessionId];
  return useMutation({
    mutationFn: (body: T) =>
      apiFetch<ExamSession>(`/api/exam-sessions/${sessionId}/papier/${path}`, {
        method: "POST",
        body: JSON.stringify(body ?? {}),
      }),
    onSuccess: (s) => qc.setQueryData(key, s),
    // 409: aşama sunucuda bitti → güncel durumu çek
    onError: () => qc.invalidateQueries({ queryKey: key }),
  });
}

/** Geri sayım: bitiş anı sunucunun; süre bitince güncel durum çekilir (sunucu aşamayı kapatır). */
function useCountdown(s: ExamSession) {
  const qc = useQueryClient();
  const [offset] = useState(() => clockOffset(s.server_time, Date.now()));
  const [left, setLeft] = useState(() => secondsLeft(s.deadline, Date.now(), offset));
  useEffect(() => {
    const id = window.setInterval(() => {
      const rest = secondsLeft(s.deadline, Date.now(), offset);
      setLeft(rest);
      if (rest <= 0) {
        window.clearInterval(id);
        // Tolerans (5 sn) geçince sunucu bir sonraki aşamaya geçer.
        window.setTimeout(() => qc.invalidateQueries({ queryKey: ["exam-session", s.id] }), 6000);
      }
    }, 500);
    return () => window.clearInterval(id);
  }, [s.deadline, s.id, offset, qc]);
  return left;
}

/**
 * Kâğıt sınav modu (P16-T04): "Aufgabenheft" (bölüm süresi, metinler arasında serbest gezinme)
 * ve ardından "Antwortbogen" (10 dk içinde cevapları aktarma; aktarılmayan görev puanlanmaz).
 * Kurallar sunucudadır (`api/app/exams/papier.py`); burası gösterir ve bildirir.
 */
export function PapierExamShell({ session: s }: { session: ExamSession & { papier: PapierState } }) {
  // Aşama değişince ekran temiz başlar.
  return s.papier.phase === "booklet" ? (
    <Aufgabenheft key={`${s.id}-heft`} session={s} />
  ) : (
    <Antwortbogen key={`${s.id}-bogen`} session={s} />
  );
}

function Aufgabenheft({ session: s }: { session: ExamSession & { papier: PapierState } }) {
  const t = useTranslations("papier.pruefung");
  const tasks = s.papier.tasks;
  const [index, setIndex] = useState(s.index);
  const [answers, setAnswers] = useState<Record<string, Responses>>(() =>
    Object.fromEntries(
      tasks.map((task) => [
        task.id,
        {
          ...Object.fromEntries(task.items.map((i) => [i.id, initialValue(i)])),
          ...(s.papier.answers[task.id] ?? {}),
        },
      ]),
    ),
  );
  const [confirming, setConfirming] = useState(false);
  const left = useCountdown(s);
  const save = usePapierAction<{ task_index: number; responses: Responses }>(s.id, "answer");
  const toBogen = usePapierAction<undefined>(s.id, "antwortbogen");
  const task = tasks[index];
  const layout = layoutEntry(task);

  // Ara kayıt: cevap değişince kısa gecikmeyle; görev değiştirirken hemen.
  const { mutate: saveDraft } = save;
  const answersRef = useRef(answers);
  const dirty = useRef(false);
  useEffect(() => {
    answersRef.current = answers;
  }, [answers]);
  const flush = useCallback(
    (i: number) => {
      if (!dirty.current) return;
      dirty.current = false;
      saveDraft({ task_index: i, responses: answersRef.current[tasks[i].id] });
    },
    [saveDraft, tasks],
  );
  useEffect(() => {
    if (!dirty.current) return;
    const id = window.setTimeout(() => flush(index), AUTOSAVE_MS);
    return () => window.clearTimeout(id);
  }, [answers, flush, index]);

  useEffect(() => {
    const warn = (e: BeforeUnloadEvent) => e.preventDefault();
    window.addEventListener("beforeunload", warn);
    return () => window.removeEventListener("beforeunload", warn);
  }, []);

  function go(i: number) {
    flush(index);
    setIndex(i);
    setConfirming(false);
    window.scrollTo({ top: 0 });
  }

  function finishHeft() {
    flush(index);
    toBogen.mutate(undefined);
  }

  const footer = (
    <div className="flex flex-col items-start gap-3">
      <div className="flex flex-wrap gap-2">
        {index > 0 && (
          <Button variant="outline" onClick={() => go(index - 1)}>
            {t("vorherigerText")}
          </Button>
        )}
        {index + 1 < tasks.length && <Button onClick={() => go(index + 1)}>{t("naechsterText")}</Button>}
      </div>
      {confirming ? (
        <div role="alertdialog" aria-labelledby="bogen-frage" className="flex flex-col gap-3 rounded-2xl border border-warning bg-warning-subtle p-4">
          <p id="bogen-frage" className="inline-flex items-start gap-2 font-medium">
            <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
            {t("zumBogenFrage")}
          </p>
          <div className="flex flex-wrap gap-2">
            <Button onClick={finishHeft} disabled={toBogen.isPending}>
              {t("jaZumBogen")}
            </Button>
            <Button variant="outline" onClick={() => setConfirming(false)} disabled={toBogen.isPending}>
              {t("abbrechen")}
            </Button>
          </div>
        </div>
      ) : (
        <Button variant="outline" onClick={() => setConfirming(true)}>
          <FileText />
          {t("zumBogen")}
        </Button>
      )}
      {save.isError && <p className="text-sm text-muted-foreground">{t("speichernFehler")}</p>}
    </div>
  );

  return (
    <div className="flex flex-col gap-6">
      <PapierBar session={s} left={left} phase="booklet">
        <nav aria-label={t("texte")} className="flex gap-1 overflow-x-auto pb-2">
          {tasks.map((x, i) => (
            <button
              key={x.id}
              type="button"
              aria-current={i === index ? "step" : undefined}
              onClick={() => go(i)}
              className={cn(
                "rounded-full px-3 py-1 text-sm whitespace-nowrap outline-none focus-visible:ring-3 focus-visible:ring-tinte-200",
                i === index ? "bg-primary text-primary-foreground" : "bg-subtle hover:bg-subtle/70",
              )}
            >
              {t("text", { n: i + 1 })}
            </button>
          ))}
        </nav>
      </PapierBar>
      <p className="rounded-[10px] bg-subtle p-3 text-sm">{t("heftHinweis")}</p>
      <TaskHeader task={task} inExam />
      <layout.component
        key={task.id}
        task={task}
        answers={answers[task.id]}
        setAnswer={(itemId, v) => {
          dirty.current = true;
          setAnswers((a) => ({ ...a, [task.id]: { ...a[task.id], [itemId]: v } }));
        }}
        disabled={toBogen.isPending}
        results={new Map()}
        renderStimulus={(st) => <StimulusView key={st.id} stimulus={st} />}
        footer={footer}
        exam
      />
    </div>
  );
}

function Antwortbogen({ session: s }: { session: ExamSession & { papier: PapierState } }) {
  const t = useTranslations("papier.pruefung");
  const left = useCountdown(s);
  const transfer = usePapierAction<{ task_index: number }>(s.id, "transfer");
  const abgeben = usePapierAction<undefined>(s.id, "abgeben");
  const [confirming, setConfirming] = useState(false);
  const done = new Set(s.papier.transferred);
  const open = openTransfers(s.papier.tasks.map((x) => x.id), s.papier.transferred);

  return (
    <div className="flex flex-col gap-6">
      <PapierBar session={s} left={left} phase="transfer" />
      <div className="flex flex-col gap-1">
        <h1 className="text-h2">{t("bogenTitel")}</h1>
        <p className="text-sm text-muted-foreground">{t("bogenText")}</p>
      </div>
      {s.papier.tasks.map((task, ti) => {
        const answers = s.papier.answers[task.id] ?? {};
        const ok = done.has(task.id);
        return (
          <section key={task.id} className={cn("flex flex-col gap-3 rounded-2xl border bg-surface p-5", ok && "border-success")}>
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-h3">
                {t("text", { n: ti + 1 })}: {task.title}
              </h2>
              {ok ? (
                <span className="inline-flex items-center gap-1.5 text-sm font-medium text-success">
                  <Check aria-hidden className="size-4" />
                  {t("uebertragen")}
                </span>
              ) : (
                <Button
                  size="sm"
                  disabled={transfer.isPending || abgeben.isPending}
                  onClick={() => transfer.mutate({ task_index: ti })}
                >
                  {t("uebertragenKnopf")}
                </Button>
              )}
            </div>
            <ol className="grid grid-cols-2 gap-1 text-sm sm:grid-cols-5">
              {task.items.map((item, ii) => {
                const label = answerLabel(item, answers[item.id]);
                return (
                  <li key={item.id} className="flex justify-between gap-2 rounded-lg bg-subtle px-3 py-1.5">
                    <span className="text-muted-foreground tabular-nums">{ii + 1}</span>
                    <span className={cn("font-medium", !label && "text-muted-foreground")}>{label ?? "–"}</span>
                  </li>
                );
              })}
            </ol>
          </section>
        );
      })}
      <div className="flex flex-col items-start gap-3">
        {confirming ? (
          <div role="alertdialog" aria-labelledby="abgeben-frage" className="flex flex-col gap-3 rounded-2xl border border-warning bg-warning-subtle p-4">
            <p id="abgeben-frage" className="inline-flex items-start gap-2 font-medium">
              <TriangleAlert aria-hidden className="mt-0.5 size-4 shrink-0" />
              {open > 0 ? t("abgebenOffen", { n: open }) : t("abgebenFrage")}
            </p>
            <div className="flex flex-wrap gap-2">
              <Button onClick={() => abgeben.mutate(undefined)} disabled={abgeben.isPending}>
                {t("jaAbgeben")}
              </Button>
              <Button variant="outline" onClick={() => setConfirming(false)} disabled={abgeben.isPending}>
                {t("abbrechen")}
              </Button>
            </div>
          </div>
        ) : (
          <Button size="lg" onClick={() => setConfirming(true)}>
            {t("abgeben")}
          </Button>
        )}
        {(transfer.isError || abgeben.isError) && <p className="text-sm text-error">{t("fehler")}</p>}
      </div>
    </div>
  );
}

function PapierBar({
  session: s,
  left,
  phase,
  children,
}: {
  session: ExamSession;
  left: number;
  phase: "booklet" | "transfer";
  children?: React.ReactNode;
}) {
  const t = useTranslations("papier.pruefung");
  const warn = isWarning(left);
  return (
    <header className="sticky top-0 z-20 -mx-4 border-b bg-surface/95 px-4 backdrop-blur">
      <div className="flex h-14 items-center gap-4">
        <span className="font-heading text-[19px] font-semibold text-primary">fluencify</span>
        <div className="flex min-w-0 flex-1 flex-col leading-tight">
          <span className="truncate text-sm font-semibold">{s.title}</span>
          <span className="text-xs text-muted-foreground">{t(phase === "booklet" ? "phaseHeft" : "phaseBogen")}</span>
        </div>
        <span
          role="timer"
          aria-label={t("restzeit", { zeit: formatCountdown(left) })}
          className={cn(
            "inline-flex items-center gap-1.5 rounded-full px-3 py-1 font-heading text-lg tabular-nums",
            warn ? "bg-error-subtle text-error" : "bg-subtle",
          )}
        >
          <Clock aria-hidden className="size-4" />
          {formatCountdown(left)}
        </span>
      </div>
      {children}
    </header>
  );
}

/** Başlangıç kartında kâğıt modunun kuralları (P16-T04). */
export function PapierStartRules() {
  const t = useTranslations("papier.pruefung");
  return (
    <ul className="flex list-disc flex-col gap-1 pl-5 text-sm">
      <li>{t("regelZeit")}</li>
      <li>{t("regelFrei")}</li>
      <li>{t("regelBogen")}</li>
      <li>{t("regelPunkte")}</li>
    </ul>
  );
}
