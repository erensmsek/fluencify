"use client";

import { useMutation, useQuery } from "@tanstack/react-query";
import { ChevronLeft, ChevronRight, Eye, EyeOff, Maximize, Radio, X } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useRef, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { ItemView } from "@/components/items/item-view";
import { StimulusView } from "@/components/practice/task-parts";
import { Button, buttonVariants } from "@/components/ui/button";
import { ApiError, apiFetch } from "@/lib/api";
import type { ItemResult, TaskPublic } from "@/lib/tasks";
import { cn } from "@/lib/utils";

import { buildSteps, clampStep, keyAction, solutionResult } from "./present-core";

type Presentation = {
  task: TaskPublic;
  solutions: { item_id: string; solution: unknown; explanation: string | null }[];
  quiz_keys: string[];
};

/**
 * Sunum modu (P13-T04, F-75): görev tahtada tam ekran, büyük yazıyla, adım adım gösterilir
 * (önce metin, sonra sorular). Çözüm öğretmen isteyince açılır. Klavye: →/Boşluk ileri,
 * ← geri, L çözüm, F tam ekran. Tek tıkla canlı quize (P12) dönüştürülebilir.
 */
export function PresentationView() {
  const t = useTranslations("praesentation");
  const { id } = useParams<{ id: string }>();
  const data = useQuery({
    queryKey: ["praesentation", id],
    queryFn: () => apiFetch<Presentation>(`/api/praesentation/${encodeURIComponent(id)}`),
    retry: false,
  });

  if (data.isPending) return <Loading />;
  if (data.isError) {
    const status = data.error instanceof ApiError ? data.error.status : 0;
    return (
      <div className="pt-10">
        <StatusPanel
          headingLevel="h1"
          title={t(status === 403 ? "nurLehrkraft" : status === 404 ? "nichtGefunden" : "fehler")}
        >
          <Link href={`/aufgabe/${encodeURIComponent(id)}`} className={buttonVariants({ variant: "outline" })}>
            {t("zurAufgabe")}
          </Link>
        </StatusPanel>
      </div>
    );
  }
  return <Slides presentation={data.data} />;
}

function Slides({ presentation: p }: { presentation: Presentation }) {
  const t = useTranslations("praesentation");
  const router = useRouter();
  const task = p.task;
  const steps = buildSteps(task);
  const [step, setStep] = useState(0);
  const [shown, setShown] = useState<Set<string>>(new Set());
  const root = useRef<HTMLDivElement>(null);
  const current = steps[step];
  const item = current?.kind === "item" ? task.items[current.index] : null;
  const solution = item ? p.solutions.find((s) => s.item_id === item.id) : undefined;
  const visible = !!item && shown.has(item.id);

  const quiz = useMutation({
    mutationFn: () =>
      apiFetch<{ id: string }>("/api/lehrkraft/quiz", {
        method: "POST",
        body: JSON.stringify({ title: task.title, question_keys: p.quiz_keys }),
      }),
    onSuccess: (q) => router.push(`/lehrkraft/quiz/${q.id}`),
  });

  const toggleSolution = useCallback(() => {
    if (!item) return;
    setShown((s) => {
      const n = new Set(s);
      if (n.has(item.id)) n.delete(item.id);
      else n.add(item.id);
      return n;
    });
  }, [item]);

  const toggleFullscreen = useCallback(() => {
    if (document.fullscreenElement) void document.exitFullscreen();
    else void root.current?.requestFullscreen?.();
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      // Ses oynatıcı veya düğmelerde Boşluk/Enter kendi işini yapsın.
      const tag = (e.target as HTMLElement | null)?.tagName;
      if ((e.key === " " || e.key === "Enter") && (tag === "BUTTON" || tag === "AUDIO" || tag === "INPUT")) return;
      const action = keyAction(e.key);
      if (!action) return;
      e.preventDefault();
      if (action === "next") setStep((s) => clampStep(s + 1, steps.length));
      else if (action === "prev") setStep((s) => clampStep(s - 1, steps.length));
      else if (action === "first") setStep(0);
      else if (action === "last") setStep(steps.length - 1);
      else if (action === "solution") toggleSolution();
      else if (action === "fullscreen") toggleFullscreen();
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [steps.length, toggleSolution, toggleFullscreen]);

  return (
    <div ref={root} className="flex min-h-dvh flex-col gap-6 bg-background py-4">
      <header className="flex flex-wrap items-center gap-3 border-b pb-3">
        <span className="font-heading text-[19px] font-semibold text-primary">fluencify</span>
        <div className="flex min-w-0 flex-1 flex-col leading-tight">
          <span className="truncate font-semibold">{task.title}</span>
          <span className="text-sm text-muted-foreground">
            {current?.kind === "item"
              ? t("frageVon", { n: current.index + 1, total: task.items.length })
              : t("material")}
          </span>
        </div>
        {p.quiz_keys.length > 0 && (
          <Button variant="outline" size="sm" onClick={() => quiz.mutate()} disabled={quiz.isPending}>
            <Radio />
            {t("liveQuiz")}
          </Button>
        )}
        <Button variant="outline" size="sm" onClick={toggleFullscreen} aria-keyshortcuts="F">
          <Maximize />
          {t("vollbild")}
        </Button>
        <Link
          href={`/aufgabe/${encodeURIComponent(task.id)}`}
          className={buttonVariants({ variant: "ghost", size: "sm" })}
          aria-label={t("beenden")}
        >
          <X />
        </Link>
      </header>
      {quiz.isError && <p className="text-sm text-error">{t("quizFehler")}</p>}

      {/* Projeksiyonda okunaklı: tüm içerik büyütülür. */}
      <main className="mx-auto w-full max-w-5xl flex-1 [zoom:1.35]" aria-live="polite">
        {current?.kind === "stimulus" ? (
          <div className="flex flex-col gap-5">
            {task.instructions && <p className="text-lg">{task.instructions}</p>}
            {task.stimulus.map((st) => (
              <StimulusView key={st.id} stimulus={st} taskId={task.id} />
            ))}
          </div>
        ) : item ? (
          <div className="flex flex-col gap-4">
            <ItemView
              key={`${item.id}-${visible}`}
              item={item}
              value={visible ? solution?.solution : undefined}
              onChange={() => {}}
              disabled
              result={
                visible && solution
                  ? (solutionResult(item, solution.solution, solution.explanation) as ItemResult)
                  : undefined
              }
            />
          </div>
        ) : null}
      </main>

      <footer className="flex flex-wrap items-center gap-3 border-t pt-3">
        <Button variant="outline" onClick={() => setStep((s) => clampStep(s - 1, steps.length))} disabled={step === 0} aria-keyshortcuts="ArrowLeft">
          <ChevronLeft />
          {t("zurueck")}
        </Button>
        <div aria-hidden className="flex flex-1 gap-1">
          {steps.map((_, i) => (
            <span key={i} className={cn("h-1.5 flex-1 rounded-full", i <= step ? "bg-primary" : "bg-subtle")} />
          ))}
        </div>
        {item && (
          <Button variant="outline" onClick={toggleSolution} aria-pressed={visible} aria-keyshortcuts="L">
            {visible ? <EyeOff /> : <Eye />}
            {t(visible ? "loesungAus" : "loesungAn")}
          </Button>
        )}
        <Button onClick={() => setStep((s) => clampStep(s + 1, steps.length))} disabled={step === steps.length - 1} aria-keyshortcuts="ArrowRight">
          {t("weiter")}
          <ChevronRight />
        </Button>
      </footer>
      <p className="text-center text-xs text-muted-foreground">{t("tasten")}</p>
    </div>
  );
}
