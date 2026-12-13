"use client";

// Öğretmen tahtası (P12-T03): projeksiyonda 1920×1080 okunaklı, tam ekran, menüsüz.
// Akış: lobby (PIN + katılanlar) → soru (geri sayım) → çözüm (dağılım) → sıralama → … → podyum.
// Tuşlar: Boşluk / → / PageDown = sonraki adım (sunum kumandası da PageDown gönderir).
import { ArrowLeft, Check, Expand, TriangleAlert, Users } from "lucide-react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { QRCodeSVG } from "qrcode.react";
import { useCallback, useEffect, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { Button, buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

import {
  CLOSE,
  type BoardRow,
  type HostView,
  type LiveQuestion,
  optionStyle,
  type ServerMessage,
  useLiveSocket,
  useOeffentlicheBasis,
  useSecondsLeft,
} from "../_lib/live";
import { type Basis, quizBeitrittUrl } from "../_lib/adresse";

export function TafelView() {
  const t = useTranslations("quiz");
  const { pin } = useParams<{ pin: string }>();
  const router = useRouter();
  const [view, setView] = useState<HostView | null>(null);
  const [deadline, setDeadline] = useState<number | null>(null);
  const [ended, setEnded] = useState(false);
  const [aktionFehler, setAktionFehler] = useState<string | null>(null);
  const [beendenFragen, setBeendenFragen] = useState(false);
  const basis = useOeffentlicheBasis();

  const onMessage = useCallback((msg: ServerMessage) => {
    if (msg.type === "state" && msg.role === "host") {
      setView(msg);
      setDeadline(msg.state === "question" && msg.question ? Date.now() + msg.question.remaining_ms : null);
      setAktionFehler(null);
    } else if (msg.type === "error") {
      setAktionFehler(msg.code);
    } else if (msg.type === "ended") {
      setEnded(true);
    }
  }, []);

  const { status, closeCode, send } = useLiveSocket(
    ended ? null : `/api/quiz/live/${encodeURIComponent(pin)}/host`,
    { onMessage },
  );

  useEffect(() => {
    if (closeCode === CLOSE.UNAUTHORIZED) router.replace(`/login?next=${encodeURIComponent(`/quiz/tafel/${pin}`)}`);
  }, [closeCode, pin, router]);

  const state = view?.state;
  const primaer = useCallback(() => {
    if (!view) return;
    if (view.state === "lobby") send({ type: "start" });
    else if (view.state === "podium") send({ type: "end" });
    else send({ type: "next" });
  }, [send, view]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === " " || e.key === "ArrowRight" || e.key === "PageDown") {
        e.preventDefault();
        primaer();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [primaer]);

  if (ended || closeCode === CLOSE.ENDED) {
    return (
      <Rahmen>
        <StatusPanel headingLevel="h1" title={t("live.beendet.titel")} text={t("live.beendet.text")}>
          <Link href="/lehrkraft/quiz" className={buttonVariants({ size: "lg" })}>
            {t("tafel.zurueck")}
          </Link>
        </StatusPanel>
      </Rahmen>
    );
  }
  if (closeCode === CLOSE.NOT_FOUND || closeCode === CLOSE.FORBIDDEN) {
    return (
      <Rahmen>
        <StatusPanel
          headingLevel="h1"
          title={closeCode === CLOSE.FORBIDDEN ? t("tafel.fehler.zugriff") : t("tafel.fehler.pin")}
        >
          <Link href="/lehrkraft/quiz" className={buttonVariants({ variant: "outline" })}>
            {t("tafel.zurueck")}
          </Link>
        </StatusPanel>
      </Rahmen>
    );
  }
  if (!view || closeCode === CLOSE.UNAUTHORIZED) {
    return (
      <Rahmen>
        <Loading />
      </Rahmen>
    );
  }

  const q = view.question;
  const letzteFrage = q ? q.index + 1 >= q.total : false;
  const primaerText =
    state === "lobby"
      ? t("tafel.starten")
      : state === "question"
        ? t("tafel.aufloesen")
        : state === "reveal"
          ? t("tafel.zurRangliste")
          : state === "leaderboard"
            ? letzteFrage
              ? t("tafel.zurSiegerehrung")
              : t("tafel.naechsteFrage")
            : t("tafel.beenden");

  return (
    <div className="flex min-h-dvh flex-col bg-canvas">
      {/* Üst şerit */}
      <header className="flex items-center justify-between gap-6 border-b bg-surface px-[2.5vw] py-[1.2vh]">
        <div className="flex min-w-0 items-center gap-3">
          {/* Projektörde göze batmaz, klavye/dokunmatikle erişilir (tam ekranda da). */}
          <Link
            href={`/lehrkraft/quiz/${view.quiz_id}`}
            aria-label={t("tafel.zurueckUebersicht")}
            title={t("tafel.zurueckUebersicht")}
            className="flex shrink-0 items-center gap-1 rounded-md px-1.5 py-1 text-sm text-muted-foreground opacity-60 outline-none hover:opacity-100 focus-visible:opacity-100 focus-visible:ring-2 focus-visible:ring-ring"
          >
            <ArrowLeft aria-hidden className="size-4" />
            <span className="hidden xl:inline">{t("tafel.uebersicht")}</span>
          </Link>
          <p className="truncate font-heading text-[clamp(1rem,1.4vw,1.75rem)] font-semibold">{view.title}</p>
        </div>
        {q && state !== "podium" && (
          <p className="shrink-0 text-[clamp(1rem,1.4vw,1.75rem)] font-medium text-muted-foreground">
            {t("live.frageVon", { n: q.index + 1, total: q.total })}
          </p>
        )}
        <div className="flex shrink-0 items-center gap-4">
          {state !== "lobby" && (
            <p className="text-[clamp(1rem,1.3vw,1.6rem)]">
              <span className="text-muted-foreground">{t("tafel.pin")}: </span>
              <span className="font-mono font-bold tracking-widest">{view.pin}</span>
            </p>
          )}
          <Button
            variant="ghost"
            size="icon"
            aria-label={t("tafel.vollbild")}
            title={t("tafel.vollbild")}
            onClick={() => void document.documentElement.requestFullscreen?.().catch(() => {})}
          >
            <Expand />
          </Button>
        </div>
      </header>

      {status === "reconnecting" && (
        <p role="status" className="bg-warning-subtle px-[2.5vw] py-2 text-center text-lg">
          {t("live.wiederverbinden")}
        </p>
      )}

      {/* İçerik */}
      <main className="flex flex-1 flex-col px-[2.5vw] py-[3vh]">
        {state === "lobby" && <Lobby view={view} basis={basis} />}
        {(state === "question" || state === "reveal") && q && (
          <FrageTafel view={view} q={q} deadline={state === "question" ? deadline : null} />
        )}
        {state === "leaderboard" && <Rangliste rows={view.leaderboard ?? []} />}
        {state === "podium" && <Podium rows={view.podium ?? []} />}
      </main>

      {/* Alt şerit: durum + eylemler */}
      <footer className="flex flex-wrap items-center justify-between gap-4 border-t bg-surface px-[2.5vw] py-[1.5vh]">
        <div className="flex items-center gap-4 text-[clamp(1rem,1.3vw,1.6rem)] text-muted-foreground">
          {(state === "question" || state === "reveal") && q && (
            <span className="font-medium text-foreground">
              {t("tafel.antworten", { n: view.answered, total: view.players.length })}
            </span>
          )}
          <span className="hidden text-base lg:inline">{t("tafel.tastatur")}</span>
          {aktionFehler && (
            <span role="alert" className="text-error">
              {t.has(`tafel.aktionFehler.${aktionFehler}`)
                ? t(`tafel.aktionFehler.${aktionFehler}`)
                : t("spiel.fehler.unbekannt")}
            </span>
          )}
        </div>
        <div className="flex items-center gap-3">
          {state !== "podium" &&
            (beendenFragen ? (
              <>
                <Button variant="outline" className="text-error" onClick={() => send({ type: "end" })}>
                  {t("tafel.wirklichBeenden")}
                </Button>
                <Button variant="ghost" onClick={() => setBeendenFragen(false)}>
                  {t("vorschau.abbrechen")}
                </Button>
              </>
            ) : (
              <Button variant="ghost" onClick={() => setBeendenFragen(true)}>
                {t("tafel.beenden")}
              </Button>
            ))}
          <Button
            size="lg"
            className="h-[clamp(54px,6vh,80px)] px-[clamp(1.5rem,2vw,3rem)] text-[clamp(1.1rem,1.4vw,1.75rem)]"
            disabled={state === "lobby" && view.players.length === 0}
            onClick={primaer}
          >
            {primaerText}
          </Button>
        </div>
      </footer>
    </div>
  );
}

function Rahmen({ children }: { children: React.ReactNode }) {
  return <div className="mx-auto flex min-h-dvh w-full max-w-3xl flex-col justify-center px-4">{children}</div>;
}

function Lobby({ view, basis }: { view: HostView; basis: Basis | null }) {
  const t = useTranslations("quiz");
  const url = basis ? quizBeitrittUrl(basis.basis, view.pin) : null;
  const adresse = basis ? `${basis.basis.replace(/^https?:\/\//, "")}/quiz` : "/quiz";
  return (
    <div className="flex flex-1 flex-col items-center gap-[4vh] text-center">
      <h1 className="sr-only">{view.title}</h1>
      <div className="flex flex-wrap items-center justify-center gap-x-[5vw] gap-y-[3vh]">
        <div className="flex flex-col items-center gap-[1vh]">
          <p className="text-[clamp(1.25rem,2vw,2.5rem)] text-muted-foreground">
            {t("tafel.beitretenAuf")} <span className="font-semibold text-foreground">{adresse}</span>
          </p>
          <p className="text-[clamp(1rem,1.5vw,1.75rem)] font-medium uppercase tracking-widest text-muted-foreground">
            {t("tafel.pin")}
          </p>
          <p className="rounded-3xl bg-surface px-[4vw] py-[2vh] font-mono text-[clamp(4rem,11vw,12rem)] leading-none font-bold tracking-[0.12em] shadow-sm">
            {view.pin}
          </p>
        </div>
        {url && (
          <figure className="flex flex-col items-center gap-[1vh]">
            {/* Tahtadan okunacak: beyaz zemin, siyah kod, etrafında boşluk, en az 240 px. */}
            <div className="rounded-3xl bg-white p-[clamp(16px,1.6vw,32px)] shadow-sm" data-qr-url={url}>
              <QRCodeSVG
                value={url}
                size={320}
                level="M"
                marginSize={2}
                bgColor="#ffffff"
                fgColor="#000000"
                title={t("tafel.qrAlt", { url })}
                className="h-[clamp(240px,30vh,420px)] w-[clamp(240px,30vh,420px)]"
              />
            </div>
            <figcaption className="flex flex-col items-center gap-[0.6vh]">
              <span className="text-[clamp(1rem,1.5vw,1.75rem)] font-semibold">{t("tafel.qrScannen")}</span>
              {basis?.nurLokal && (
                <span
                  role="note"
                  className="flex items-center gap-2 rounded-xl bg-warning-subtle px-3 py-1.5 text-base"
                >
                  <TriangleAlert aria-hidden className="size-5 shrink-0" />
                  {t("tafel.nurLokal")}
                </span>
              )}
            </figcaption>
          </figure>
        )}
      </div>
      <p className="flex items-center gap-3 text-[clamp(1.25rem,1.8vw,2.25rem)] font-semibold">
        <Users aria-hidden className="size-[1.2em]" />
        {t("tafel.spieler", { n: view.players.length })}
      </p>
      {view.players.length === 0 ? (
        <p className="text-[clamp(1rem,1.5vw,1.75rem)] text-muted-foreground">{t("tafel.warten")}</p>
      ) : (
        <ul className="flex max-w-[90vw] flex-wrap justify-center gap-3">
          {view.players.map((p) => (
            <li
              key={p.nickname}
              className={cn(
                "rounded-full border bg-surface px-5 py-2 text-[clamp(1rem,1.5vw,1.75rem)] font-medium",
                !p.connected && "opacity-40",
              )}
            >
              {p.nickname}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function FrageTafel({ view, q, deadline }: { view: HostView; q: LiveQuestion; deadline: number | null }) {
  const t = useTranslations("quiz");
  const sekunden = useSecondsLeft(deadline);
  const reveal = view.state === "reveal";
  const verteilung = view.distribution ?? {};
  const maxAnzahl = Math.max(1, ...Object.values(verteilung));

  return (
    <div className="flex flex-1 flex-col gap-[3vh]">
      <div className="flex items-start gap-[2vw]">
        <h1 className="flex-1 font-heading text-[clamp(1.75rem,3.2vw,4rem)] leading-tight font-semibold tracking-[-0.02em]">
          {q.prompt}
        </h1>
        {!reveal && (
          <div
            role="timer"
            aria-label={sekunden == null ? undefined : t("live.sekunden", { s: sekunden })}
            className={cn(
              "flex size-[clamp(5rem,9vw,10rem)] shrink-0 items-center justify-center rounded-full border-[6px] border-primary font-mono text-[clamp(2rem,4vw,4.5rem)] font-bold tabular-nums",
              sekunden != null && sekunden <= 5 && "border-error text-error",
            )}
          >
            {sekunden ?? q.seconds}
          </div>
        )}
      </div>

      {reveal && (
        <div aria-hidden className="flex h-[18vh] items-end justify-center gap-[3vw]">
          {q.options.map((o, i) => {
            const n = verteilung[o.id] ?? 0;
            const s = optionStyle(i);
            return (
              <div key={o.id} className="flex h-full w-[8vw] flex-col items-center justify-end gap-1">
                <span className="text-[clamp(1rem,1.6vw,2rem)] font-bold tabular-nums">{n}</span>
                <div
                  className={cn("w-full rounded-t-lg", s.className, o.id !== q.answer && "opacity-40")}
                  style={{ height: `${Math.max(4, (n / maxAnzahl) * 100)}%` }}
                />
              </div>
            );
          })}
        </div>
      )}

      <ul className="grid flex-1 auto-rows-fr gap-[1.5vw] sm:grid-cols-2">
        {q.options.map((o, i) => {
          const s = optionStyle(i);
          const richtig = reveal && o.id === q.answer;
          return (
            <li
              key={o.id}
              className={cn(
                "flex min-h-[10vh] items-center gap-[1.2vw] rounded-2xl px-[1.5vw] py-[1.5vh] text-[clamp(1.25rem,2.2vw,2.75rem)] font-semibold",
                s.className,
                reveal && !richtig && "opacity-40",
                richtig && "ring-8 ring-success",
              )}
            >
              <span className="flex size-[1.6em] shrink-0 items-center justify-center rounded-lg bg-white/20 font-mono">
                {s.letter}
              </span>
              <span className="flex-1">{o.text}</span>
              {richtig && <Check aria-label={t("tafel.richtig")} className="size-[1.3em] shrink-0" />}
              {reveal && (
                <span className="sr-only">
                  {verteilung[o.id] ?? 0}
                </span>
              )}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

function Rangliste({ rows }: { rows: BoardRow[] }) {
  const t = useTranslations("quiz");
  return (
    <div className="mx-auto flex w-full max-w-[70vw] flex-col gap-[2vh]">
      <h1 className="text-center font-heading text-[clamp(2rem,3.5vw,4.5rem)] font-semibold">{t("live.rangliste")}</h1>
      <ol className="flex flex-col gap-[1.2vh]">
        {rows.map((r) => (
          <li
            key={r.nickname}
            className={cn(
              "flex items-center gap-[2vw] rounded-2xl border bg-surface px-[2vw] py-[1.5vh] text-[clamp(1.25rem,2.2vw,2.75rem)]",
              r.rank === 1 && "border-marker bg-marker-subtle",
            )}
          >
            <span className="w-[2.5em] font-mono font-bold tabular-nums">{r.rank}.</span>
            <span className="flex-1 truncate font-semibold">{r.nickname}</span>
            <span className="font-mono font-bold tabular-nums">{r.score}</span>
          </li>
        ))}
      </ol>
    </div>
  );
}

function Podium({ rows }: { rows: BoardRow[] }) {
  const t = useTranslations("quiz");
  // Görsel sıra: 2 – 1 – 3
  const reihenfolge = [rows[1], rows[0], rows[2]];
  const hoehe = ["h-[28vh]", "h-[38vh]", "h-[20vh]"];
  return (
    <div className="flex flex-1 flex-col items-center gap-[3vh]">
      <h1 className="font-heading text-[clamp(2rem,3.5vw,4.5rem)] font-semibold">{t("live.siegerehrung")}</h1>
      <ol className="flex flex-1 items-end justify-center gap-[2vw]">
        {reihenfolge.map((r, i) =>
          r ? (
            <li key={r.nickname} value={r.rank} className="flex w-[18vw] flex-col items-center gap-[1vh]">
              <span className="max-w-full truncate text-[clamp(1.25rem,2.2vw,2.75rem)] font-semibold">{r.nickname}</span>
              <span className="font-mono text-[clamp(1rem,1.6vw,2rem)] tabular-nums text-muted-foreground">
                {t("live.punkte", { n: r.score })}
              </span>
              <div
                className={cn(
                  "flex w-full items-start justify-center rounded-t-2xl pt-[2vh] font-heading text-[clamp(3rem,6vw,7rem)] font-bold",
                  hoehe[i],
                  r.rank === 1 ? "bg-marker text-on-marker" : "bg-primary text-primary-foreground",
                )}
              >
                {r.rank}
              </div>
            </li>
          ) : (
            <li key={`leer-${i}`} aria-hidden className="w-[18vw]" />
          ),
        )}
      </ol>
    </div>
  );
}
