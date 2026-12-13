"use client";

import {
  Circle,
  FastForward,
  Mic,
  Play,
  RotateCcw,
  Send,
  Square,
  Volume2,
} from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useRef, useState } from "react";

import { DemoAudio } from "@/components/demo/demo-audio";
import { StimulusView } from "@/components/practice/task-parts";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { formatClock } from "@/lib/recorder-core";
import {
  answerSeconds,
  nextPhase,
  phaseSeconds,
  remainingSeconds,
  sopiControls,
  sopiPhases,
  stimulusVisible,
  type SopiPhase,
} from "@/lib/sopi-core";
import type { TaskPublic } from "@/lib/tasks";
import { cn } from "@/lib/utils";

import { LevelMeter } from "./level-meter";
import { MicError } from "./mic-error";
import { MicTest } from "./mic-test";
import { useRecorder, type Recording } from "./use-recorder";

/** Kısa sinyal sesi (kayıt başlıyor); ses dosyası gerekmez. */
function playSignal(): Promise<void> {
  return new Promise((resolve) => {
    const Ctx =
      window.AudioContext ??
      (window as unknown as { webkitAudioContext?: typeof AudioContext })
        .webkitAudioContext;
    if (!Ctx) return resolve();
    const ctx = new Ctx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.frequency.value = 880;
    gain.gain.setValueAtTime(0.0001, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.3, ctx.currentTime + 0.02);
    gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + 0.45);
    osc.connect(gain).connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + 0.5);
    osc.onended = () => {
      void ctx.close().catch(() => {});
      resolve();
    };
  });
}

/**
 * SOPI akışı (P05-T06): Situation → (Lesezeit, SPR-3) → (Gesprächspartner) → Vorbereitung →
 * Signalton + automatische Aufnahme → Ende. Şema: P05 devir notları (T01).
 * `exam`: atlama, erken bitirme, dinleme ve yeniden kayıt kapalı; kayıt bitince hemen gönderilir.
 */
export function SopiFlow({
  task,
  exam = false,
  onSubmit,
}: {
  task: TaskPublic;
  exam?: boolean;
  onSubmit: (rec: Recording) => void;
}) {
  const t = useTranslations("sprechen.sopi");
  const phases = sopiPhases(task);
  const controls = sopiControls(exam);
  const answerSecs = answerSeconds(task);
  const [phase, setPhase] = useState<SopiPhase>("intro");
  const [startedAt, setStartedAt] = useState(0);
  const [now, setNow] = useState(0);
  const [notes, setNotes] = useState("");
  const [partnerBlocked, setPartnerBlocked] = useState(false);
  // Bir kayıt yalnızca bir kez gönderilir.
  const [sent, setSent] = useState(false);
  const partnerAudio = useRef<HTMLAudioElement | null>(null);

  const recorder = useRecorder({
    maxSeconds: answerSecs,
    onRecorded: (rec) => {
      setPhase("done");
      if (controls.autoSubmit) {
        setSent(true);
        onSubmit(rec);
      }
    },
  });

  const goTo = useCallback((p: SopiPhase) => {
    setPhase(p);
    const ts = performance.now();
    setStartedAt(ts);
    setNow(ts);
  }, []);
  const advance = useCallback(
    () => goTo(nextPhase(phases, phase)),
    [goTo, phases, phase],
  );

  // Geri sayım saati
  const seconds = phaseSeconds(task, phase);
  const timed = phase === "reading" || phase === "prep";
  useEffect(() => {
    if (!timed || seconds == null) return;
    const id = window.setInterval(() => {
      const ts = performance.now();
      if ((ts - startedAt) / 1000 >= seconds) advance();
      else setNow(ts);
    }, 250);
    return () => window.clearInterval(id);
  }, [timed, seconds, startedAt, advance]);
  const elapsed = (now - startedAt) / 1000;

  // Sinyal sesi → kayıt otomatik başlar
  const { start } = recorder;
  useEffect(() => {
    if (phase !== "answer") return;
    let cancelled = false;
    void playSignal().then(() => {
      if (!cancelled) void start();
    });
    return () => {
      cancelled = true;
    };
  }, [phase, start]);

  // Muhatap sesi bir kez çalınır; tarayıcı otomatik oynatmayı engellerse (ör. Safari) düğme çıkar.
  useEffect(() => {
    if (phase !== "partner") return;
    partnerAudio.current?.play().catch(() => setPartnerBlocked(true));
  }, [phase]);

  const begin = async () => {
    if (await recorder.requestMic()) goTo(nextPhase(phases, "intro"));
  };

  const retake = () => {
    recorder.reset();
    setSent(false);
    goTo(phases.includes("prep") ? "prep" : "answer");
  };

  const visible = task.stimulus.filter(
    (s) => s.kind !== "audio" && stimulusVisible(task, s, phase),
  );
  const readingHidden =
    phases.includes("reading") && phase !== "intro" && phase !== "reading";
  const partner = task.stimulus.find((s) => s.kind === "audio" && s.src);
  const item = task.items[0];

  return (
    <div className="flex flex-col gap-5">
      <PhaseSteps phases={phases} current={phase} />

      {(visible.length > 0 || readingHidden) && (
        <div className="flex flex-col gap-4">
          {visible.map((s) => (
            <StimulusView key={s.id} stimulus={s} taskId={task.id} />
          ))}
          {readingHidden && (
            <p className="rounded-2xl border border-dashed px-5 py-4 text-sm text-muted-foreground">
              {t("textAusgeblendet")}
            </p>
          )}
        </div>
      )}

      {item.prompt && phase !== "intro" && (
        <p className="font-medium">{item.prompt}</p>
      )}

      {recorder.status === "error" && recorder.error && (
        <MicError kind={recorder.error} />
      )}

      {phase === "intro" && (
        <section className="flex flex-col gap-4 rounded-2xl border bg-surface p-5">
          <p className="text-sm">{t(exam ? "introPruefung" : "introUebung")}</p>
          <ul className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-muted-foreground">
            {task.timing.stimulus_visible_seconds ? (
              <li>
                {t("lesezeit", {
                  zeit: formatClock(task.timing.stimulus_visible_seconds),
                })}
              </li>
            ) : null}
            {task.timing.prep_seconds ? (
              <li>
                {t("vorbereitungszeit", {
                  zeit: formatClock(task.timing.prep_seconds),
                })}
              </li>
            ) : null}
            <li>{t("sprechzeit", { zeit: formatClock(answerSecs) })}</li>
          </ul>
          <details className="rounded-xl border px-4 py-2 text-sm">
            <summary className="cursor-pointer py-1 font-medium">
              {t("mikrofonPruefen")}
            </summary>
            <div className="pt-2 pb-2">
              <MicTest />
            </div>
          </details>
          <Button
            className="self-start"
            onClick={() => void begin()}
            disabled={recorder.status === "requesting"}
          >
            <Play />
            {recorder.status === "requesting" ? t("erlaubnis") : t("start")}
          </Button>
          {!exam && (
            <DemoAudio
              taskId={task.id}
              onSubmit={(rec) => {
                setPhase("done");
                setSent(true);
                onSubmit(rec);
              }}
            />
          )}
        </section>
      )}

      {phase === "reading" && seconds != null && (
        <Countdown
          label={t("lesen")}
          hint={t("lesenHinweis")}
          total={seconds}
          elapsed={elapsed}
          onSkip={controls.skip ? advance : undefined}
          skipLabel={t("ueberspringen")}
        />
      )}

      {phase === "partner" && partner?.src && (
        <section
          aria-live="polite"
          className="flex flex-col gap-3 rounded-2xl border bg-surface p-5"
        >
          <p className="inline-flex items-center gap-2 font-medium">
            <Volume2 aria-hidden className="size-4 text-primary" />
            {t("partnerSpricht")}
          </p>
          <audio
            ref={partnerAudio}
            src={partner.src}
            onEnded={advance}
            onPlay={() => setPartnerBlocked(false)}
            onError={advance}
          />
          {partnerBlocked && (
            <Button
              className="self-start"
              onClick={() => void partnerAudio.current?.play()}
            >
              <Play />
              {t("abspielen")}
            </Button>
          )}
          {controls.skip && (
            <Button
              variant="ghost"
              size="sm"
              className="self-start"
              onClick={advance}
            >
              <FastForward />
              {t("weiter")}
            </Button>
          )}
        </section>
      )}

      {phase === "prep" && seconds != null && (
        <Countdown
          label={t("vorbereitung")}
          hint={t("vorbereitungHinweis")}
          total={seconds}
          elapsed={elapsed}
          onSkip={controls.skip ? advance : undefined}
          skipLabel={t("ueberspringen")}
        />
      )}

      {(phase === "prep" || phase === "answer") && (
        <div className="flex flex-col gap-1.5">
          <label htmlFor="sopi-notizen" className="text-sm font-medium">
            {t("notizen")}
          </label>
          <Textarea
            id="sopi-notizen"
            rows={4}
            value={notes}
            onChange={(e) => setNotes(e.target.value)}
            placeholder={t("notizenHinweis")}
          />
        </div>
      )}

      {phase === "answer" && (
        <section
          aria-live="polite"
          className="flex flex-col gap-3 rounded-2xl border border-error/40 bg-surface p-5"
        >
          {recorder.status === "recording" ? (
            <>
              <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
                <span className="inline-flex items-center gap-1.5 text-sm font-semibold text-error">
                  <Circle
                    aria-hidden
                    className="size-3 animate-pulse fill-error"
                  />
                  {t("sprechen")}
                </span>
                <span
                  className="font-heading text-2xl tabular-nums"
                  aria-live="off"
                >
                  {formatClock(remainingSeconds(answerSecs, recorder.elapsed))}
                </span>
                <LevelMeter
                  level={recorder.level}
                  label={t("pegel")}
                  className="ml-auto"
                />
              </div>
              <Bar
                ratio={recorder.elapsed / answerSecs}
                className="bg-error"
                label={t("restzeit")}
              />
              {controls.stopEarly && (
                <Button
                  variant="outline"
                  className="self-start"
                  onClick={recorder.stop}
                >
                  <Square className="fill-current" />
                  {t("beenden")}
                </Button>
              )}
            </>
          ) : (
            <p className="inline-flex items-center gap-2 font-medium">
              <Mic aria-hidden className="size-4 text-error" />
              {t("signal")}
            </p>
          )}
        </section>
      )}

      {phase === "done" && recorder.recording && !sent && controls.review && (
        <section className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
          <p className="text-sm text-muted-foreground">
            {t("fertig", {
              dauer: formatClock(recorder.recording.durationMs / 1000),
            })}
          </p>
          <audio
            controls
            src={recorder.recording.url}
            className="w-full"
            aria-label={t("anhoeren")}
          />
          <div className="flex flex-wrap gap-2">
            <Button
              onClick={() => {
                setSent(true);
                onSubmit(recorder.recording!);
              }}
            >
              <Send />
              {t("senden")}
            </Button>
            <Button variant="outline" onClick={retake}>
              <RotateCcw />
              {t("neu")}
            </Button>
          </div>
        </section>
      )}
    </div>
  );
}

function PhaseSteps({
  phases,
  current,
}: {
  phases: SopiPhase[];
  current: SopiPhase;
}) {
  const t = useTranslations("sprechen.sopi.schritte");
  const shown = phases.filter((p) => p !== "done");
  const idx = current === "done" ? shown.length : shown.indexOf(current);
  return (
    <ol
      className="flex flex-wrap gap-x-1 gap-y-2 text-xs"
      aria-label={t("titel")}
    >
      {shown.map((p, i) => (
        <li
          key={p}
          aria-current={i === idx ? "step" : undefined}
          className={cn(
            "rounded-full px-3 py-1",
            i === idx
              ? "bg-primary text-primary-foreground"
              : i < idx
                ? "bg-primary-subtle"
                : "bg-subtle text-muted-foreground",
          )}
        >
          {t(p)}
        </li>
      ))}
    </ol>
  );
}

function Countdown({
  label,
  hint,
  total,
  elapsed,
  onSkip,
  skipLabel,
}: {
  label: string;
  hint: string;
  total: number;
  elapsed: number;
  onSkip?: () => void;
  skipLabel: string;
}) {
  const rest = remainingSeconds(total, elapsed);
  return (
    <section className="flex flex-col gap-3 rounded-2xl border bg-surface p-5">
      <div className="flex flex-wrap items-baseline justify-between gap-2">
        <h2 className="font-semibold">{label}</h2>
        <span
          className="font-heading text-2xl tabular-nums"
          role="timer"
          aria-live="off"
        >
          {formatClock(rest)}
        </span>
      </div>
      <Bar
        ratio={elapsed / total}
        className="bg-primary"
        label={`${label}: ${formatClock(rest)}`}
      />
      <p className="text-sm text-muted-foreground">{hint}</p>
      {onSkip && (
        <Button
          variant="ghost"
          size="sm"
          className="self-start"
          onClick={onSkip}
        >
          <FastForward />
          {skipLabel}
        </Button>
      )}
    </section>
  );
}

function Bar({
  ratio,
  className,
  label,
}: {
  ratio: number;
  className: string;
  label: string;
}) {
  const r = Math.max(0, Math.min(1, ratio));
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(r * 100)}
      className="h-1.5 overflow-hidden rounded-full bg-subtle"
    >
      <div
        className={cn("h-full rounded-full transition-[width]", className)}
        style={{ width: `${r * 100}%` }}
      />
    </div>
  );
}
