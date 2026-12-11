"use client";

// Ses oynatıcı (P03-T03). İki mod:
// - practice: oynat/durdur, 10 sn ileri/geri, konum çubuğu, 0,75×/1×, tekrar dinleme,
//   dinledikten sonra transkript.
// - exam: preview geri sayımı → ses kendiliğinden bir kez çalar (sarma/duraklatma yok) →
//   review geri sayımı → bitti. Aşamalar `onPhaseChange` ile dışarı verilir (P06 sınav motoru).
//   Dinleme durumu sunucudaki denemede tutulur (`audio_played_at`); sayfa yenilense bile ses
//   baştan çalmaz, gerçek zamana göre kaldığı yerden sürer.

import { FileText, Headphones, Pause, Play, RotateCcw, RotateCw, Undo2 } from "lucide-react";
import { useTranslations } from "next-intl";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import {
  clampSeek,
  formatTime,
  initialExamState,
  PLAYBACK_RATES,
  secondsLeft,
  SKIP_SECONDS,
  type AudioPhase,
  type ExamState,
} from "@/lib/audio-phase";
import { cn } from "@/lib/utils";

export type { AudioPhase } from "@/lib/audio-phase";

type CommonProps = {
  src: string;
  /** Ekran okuyucular için ad (ör. stimulus başlığı) */
  label?: string | null;
  className?: string;
};

export type PracticeAudioProps = CommonProps & {
  mode: "practice";
  /** Ses en az bir kez sonuna kadar dinlendikten sonra gösterilecek transkript paneli */
  renderTranscript?: () => ReactNode;
};

export type ExamAudioProps = CommonProps & {
  mode: "exam";
  previewSeconds?: number | null;
  reviewSeconds?: number | null;
  /** Sunucuya kaydedilmiş ilk çalınma anı (ISO); yoksa ses henüz çalınmadı. */
  playedAt?: string | null;
  /** Ses gerçekten çalmaya başladığında bir kez çağrılır (sunucuya kaydetmek için). */
  onPlayStart?: () => void;
  onPhaseChange?: (phase: AudioPhase) => void;
};

export type AudioPlayerProps = PracticeAudioProps | ExamAudioProps;

export function AudioPlayer(props: AudioPlayerProps) {
  return props.mode === "exam" ? <ExamAudio {...props} /> : <PracticeAudio {...props} />;
}

// ----------------------------------------------------------------------------- ortak

/** `<audio>` öğesinin süre ve konum bilgisini React durumuna taşır. */
function useAudioElement(onEndedCallback?: () => void) {
  const ref = useRef<HTMLAudioElement>(null);
  const endedCb = useRef(onEndedCallback);
  useEffect(() => {
    endedCb.current = onEndedCallback;
  });
  const [duration, setDuration] = useState<number | null>(null);
  const [current, setCurrent] = useState(0);
  const [playing, setPlaying] = useState(false);
  const [ended, setEnded] = useState(false);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    const el = ref.current;
    if (!el) return;
    const onMeta = () => setDuration(Number.isFinite(el.duration) ? el.duration : null);
    const onTime = () => setCurrent(el.currentTime);
    const onPlay = () => {
      setPlaying(true);
      setEnded(false);
    };
    const onPause = () => setPlaying(false);
    const onEnded = () => {
      setPlaying(false);
      setEnded(true);
      endedCb.current?.();
    };
    const onError = () => setFailed(true);
    // Öğe, olay dinleyicileri eklenmeden önce yüklenmiş olabilir.
    if (el.readyState >= 1) onMeta();
    el.addEventListener("loadedmetadata", onMeta);
    el.addEventListener("durationchange", onMeta);
    el.addEventListener("timeupdate", onTime);
    el.addEventListener("play", onPlay);
    el.addEventListener("pause", onPause);
    el.addEventListener("ended", onEnded);
    el.addEventListener("error", onError);
    return () => {
      el.removeEventListener("loadedmetadata", onMeta);
      el.removeEventListener("durationchange", onMeta);
      el.removeEventListener("timeupdate", onTime);
      el.removeEventListener("play", onPlay);
      el.removeEventListener("pause", onPause);
      el.removeEventListener("ended", onEnded);
      el.removeEventListener("error", onError);
    };
  }, []);

  return { ref, duration, current, playing, ended, failed };
}

function Frame({ label, children, className }: { label?: string | null; children: ReactNode; className?: string }) {
  const t = useTranslations("audio");
  return (
    <div
      role="group"
      aria-label={label ? t("playerMitTitel", { titel: label }) : t("player")}
      className={cn("flex flex-col gap-3 rounded-xl border bg-subtle px-4 py-3.5", className)}
    >
      {children}
    </div>
  );
}

function ProgressBar({ value, max, className }: { value: number; max: number | null; className?: string }) {
  const pct = max && max > 0 ? Math.min(100, (value / max) * 100) : 0;
  return (
    <div aria-hidden className={cn("h-2 w-full overflow-hidden rounded-full bg-surface", className)}>
      <div className="h-full rounded-full bg-hoeren transition-[width] duration-200" style={{ width: `${pct}%` }} />
    </div>
  );
}

function LoadError() {
  const t = useTranslations("audio");
  return <p className="text-sm text-error">{t("ladefehler")}</p>;
}

// ----------------------------------------------------------------------------- practice

function PracticeAudio({ src, label, className, renderTranscript }: PracticeAudioProps) {
  const t = useTranslations("audio");
  const [heard, setHeard] = useState(false);
  const { ref, duration, current, playing, failed } = useAudioElement(() => setHeard(true));
  const [rate, setRate] = useState<number>(1);
  const [showTranscript, setShowTranscript] = useState(false);

  useEffect(() => {
    if (ref.current) ref.current.playbackRate = rate;
  }, [rate, ref]);

  function toggle() {
    const el = ref.current;
    if (!el) return;
    if (el.paused) void el.play().catch(() => undefined);
    else el.pause();
  }

  function seekTo(target: number) {
    const el = ref.current;
    if (el) el.currentTime = clampSeek(target, duration);
  }

  function restart() {
    seekTo(0);
    void ref.current?.play().catch(() => undefined);
  }

  return (
    <Frame label={label} className={className}>
      <audio ref={ref} src={src} preload="metadata" />
      {failed ? (
        <LoadError />
      ) : (
        <>
          <div className="flex items-center gap-3">
            <Button
              size="icon-lg"
              className="rounded-full"
              onClick={toggle}
              aria-label={playing ? t("pause") : t("abspielen")}
            >
              {playing ? <Pause /> : <Play />}
            </Button>
            <div className="flex min-w-0 flex-1 flex-col gap-1">
              <input
                type="range"
                min={0}
                max={duration ?? 0}
                step={0.1}
                value={Math.min(current, duration ?? 0)}
                onChange={(e) => seekTo(Number(e.target.value))}
                disabled={!duration}
                aria-label={t("position")}
                aria-valuetext={`${formatTime(current)} / ${formatTime(duration)}`}
                className="w-full accent-hoeren"
              />
              <p className="text-xs text-muted-foreground tabular-nums">
                {formatTime(current)} / {formatTime(duration)}
              </p>
            </div>
          </div>
          <div className="flex flex-wrap items-center gap-1.5">
            <Button
              variant="ghost"
              size="sm"
              onClick={() => seekTo(current - SKIP_SECONDS)}
              aria-label={t("zurueck", { n: SKIP_SECONDS })}
            >
              <RotateCcw />
              {SKIP_SECONDS} s
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => seekTo(current + SKIP_SECONDS)}
              aria-label={t("vor", { n: SKIP_SECONDS })}
            >
              <RotateCw />
              {SKIP_SECONDS} s
            </Button>
            <div role="radiogroup" aria-label={t("tempo")} className="flex items-center gap-1">
              {PLAYBACK_RATES.map((r) => (
                <Button
                  key={r}
                  role="radio"
                  aria-checked={rate === r}
                  variant={rate === r ? "secondary" : "ghost"}
                  size="sm"
                  onClick={() => setRate(r)}
                  className="tabular-nums"
                >
                  {r.toLocaleString("de-DE")}×
                </Button>
              ))}
            </div>
            {heard && (
              <Button variant="ghost" size="sm" onClick={restart}>
                <Undo2 />
                {t("nochmal")}
              </Button>
            )}
            {heard && renderTranscript && (
              <Button
                variant="outline"
                size="sm"
                className="ml-auto"
                aria-expanded={showTranscript}
                onClick={() => setShowTranscript((v) => !v)}
              >
                <FileText />
                {showTranscript ? t("transkriptVerbergen") : t("transkriptZeigen")}
              </Button>
            )}
          </div>
          {!heard && renderTranscript && <p className="text-xs text-muted-foreground">{t("transkriptHinweis")}</p>}
          {heard && showTranscript && renderTranscript?.()}
        </>
      )}
    </Frame>
  );
}

// ----------------------------------------------------------------------------- exam

function ExamAudio({
  src,
  label,
  className,
  previewSeconds,
  reviewSeconds,
  playedAt,
  onPlayStart,
  onPhaseChange,
}: ExamAudioProps) {
  const t = useTranslations("audio");
  const [state, setState] = useState<ExamState | null>(null);
  const [now, setNow] = useState(() => Date.now());
  // Ses bitti → review (veya review süresi yoksa done).
  const { ref, duration, current, failed } = useAudioElement(() => {
    const ts = Date.now();
    setNow(ts); // geri sayım ilk karede doğru süreyi göstersin
    setState((prev) => {
      if (prev?.phase !== "listening") return prev;
      const review = reviewSeconds ?? 0;
      return review > 0 ? { phase: "review", reviewEndsAt: ts + review * 1000 } : { phase: "done" };
    });
  });
  const [blocked, setBlocked] = useState(false);
  const startReported = useRef(false);
  const playedAtMs = playedAt ? Date.parse(playedAt) : null;

  // Başlangıç durumu: ses hiç çalınmadıysa hemen preview; çalındıysa süreyi bilmek gerekir.
  useEffect(() => {
    if (state !== null) return;
    if (playedAtMs != null && duration == null) return;
    startReported.current = playedAtMs != null;
    const ts = Date.now();
    /* eslint-disable react-hooks/set-state-in-effect -- yükleme anına bağlı tek seferlik hesap */
    setNow(ts);
    setState(
      initialExamState({
        playedAt: playedAtMs,
        durationSeconds: duration,
        previewSeconds: previewSeconds ?? 0,
        reviewSeconds: reviewSeconds ?? 0,
        now: ts,
      }),
    );
    /* eslint-enable react-hooks/set-state-in-effect */
  }, [state, playedAtMs, duration, previewSeconds, reviewSeconds]);

  const phase = state?.phase ?? null;

  useEffect(() => {
    if (phase) onPhaseChange?.(phase);
  }, [phase, onPhaseChange]);

  // Geri sayımlar için saat: preview bitince listening, review bitince done.
  useEffect(() => {
    if (phase !== "preview" && phase !== "review") return;
    const id = window.setInterval(() => {
      const tick = Date.now();
      setNow(tick);
      setState((prev) => {
        if (prev?.phase === "preview" && secondsLeft(prev.previewEndsAt, tick) === 0) {
          return { phase: "listening", offsetSeconds: 0 };
        }
        if (prev?.phase === "review" && secondsLeft(prev.reviewEndsAt, tick) === 0) return { phase: "done" };
        return prev;
      });
    }, 250);
    return () => window.clearInterval(id);
  }, [phase]);

  const play = useCallback(
    (offsetSeconds: number) => {
      const el = ref.current;
      if (!el) return;
      if (offsetSeconds > 0) el.currentTime = offsetSeconds;
      el.play().then(
        () => {
          setBlocked(false);
          if (!startReported.current) {
            startReported.current = true;
            onPlayStart?.();
          }
        },
        // Tarayıcı kendiliğinden oynatmayı engelledi: tek tıkla başlatma düğmesi gösterilir.
        () => setBlocked(true),
      );
    },
    [ref, onPlayStart],
  );

  // listening başladı → çal (yenilendiyse kaldığı yerden)
  useEffect(() => {
    if (phase === "listening") play(state?.offsetSeconds ?? 0);
    // Yalnızca aşamaya girerken bir kez.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase]);

  // Sınav modunda duraklatma yok: medya tuşlarıyla durdurulursa ses devam eder.
  useEffect(() => {
    const el = ref.current;
    if (!el || phase !== "listening") return;
    const resume = () => {
      if (!el.ended) void el.play().catch(() => setBlocked(true));
    };
    el.addEventListener("pause", resume);
    return () => el.removeEventListener("pause", resume);
  }, [phase, ref]);

  let body: ReactNode = null;
  if (failed) body = <LoadError />;
  else if (phase === "preview") {
    const left = secondsLeft(state?.previewEndsAt, now);
    body = (
      <>
        <PhaseLine icon={<Headphones />} text={t("phase.preview", { zeit: formatTime(left) })} />
        <ProgressBar value={(previewSeconds ?? 0) - left} max={previewSeconds ?? 0} className="[&>div]:bg-primary" />
      </>
    );
  } else if (phase === "listening") {
    body = (
      <>
        <PhaseLine icon={<Headphones />} text={t("phase.listening")} live />
        <ProgressBar value={current} max={duration} />
        {blocked && (
          <div className="flex flex-wrap items-center gap-3">
            <Button onClick={() => play(playedAtMs != null ? (Date.now() - playedAtMs) / 1000 : 0)}>
              <Play />
              {t("starten")}
            </Button>
            <p className="text-xs text-muted-foreground">{t("blockiert")}</p>
          </div>
        )}
      </>
    );
  } else if (phase === "review") {
    const left = secondsLeft(state?.reviewEndsAt, now);
    body = (
      <>
        <PhaseLine text={t("phase.review", { zeit: formatTime(left) })} />
        <ProgressBar value={left} max={reviewSeconds ?? 0} className="[&>div]:bg-warning" />
      </>
    );
  } else if (phase === "done") {
    body = <PhaseLine text={t("phase.done")} />;
  } else {
    body = <p className="text-sm text-muted-foreground">{t("laedt")}</p>;
  }

  return (
    <Frame label={label} className={className}>
      {/* Kontroller yok: sınav modunda sarma ve duraklatma kapalı. */}
      <audio ref={ref} src={src} preload="auto" />
      <p className="text-overline text-muted-foreground uppercase">{t("einmal")}</p>
      {body}
    </Frame>
  );
}

function PhaseLine({ icon, text, live }: { icon?: ReactNode; text: string; live?: boolean }) {
  return (
    <p
      aria-live={live ? "polite" : "off"}
      className="inline-flex items-center gap-2 text-sm font-medium [&_svg]:size-4 [&_svg]:text-hoeren"
    >
      {icon}
      <span className="tabular-nums">{text}</span>
    </p>
  );
}
