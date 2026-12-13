"use client";

// Öğrenci telefonu (P12-T04): PIN + takma ad ile katılım (hesap gerekmez; girişliyse ad önerilir),
// büyük cevap düğmeleri, anlık geri bildirim, kendi sırası. 360 px için tasarlandı.
// Bağlantı koparsa veya sayfa yenilenirse saklanan token ile aynı oyuncu olarak geri dönülür.
import { CheckCircle2, Clock, Trophy, XCircle } from "lucide-react";
import { useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useCallback, useState, useSyncExternalStore } from "react";

import { Loading } from "@/components/common/loading";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiError, apiFetch } from "@/lib/api";
import { useCurrentUser } from "@/lib/auth";
import { cn } from "@/lib/utils";

import {
  CLOSE,
  type PlayerView,
  type ServerMessage,
  optionStyle,
  useLiveSocket,
  useSecondsLeft,
} from "../_lib/live";

type Gespeichert = { token: string; nickname: string };

const NAME_KEY = "fluencify.quiz.name";
const sitzungKey = (pin: string) => `fluencify.quiz.${pin}`;

function lesen<T>(key: string): T | null {
  try {
    const raw = window.localStorage.getItem(key);
    return raw ? (JSON.parse(raw) as T) : null;
  } catch {
    return null;
  }
}

function schreiben(key: string, value: unknown) {
  try {
    if (value == null) window.localStorage.removeItem(key);
    else window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // gizli mod vb.: yeniden katılım bu cihazda çalışmaz, oyun yine oynanır
  }
}

type Schritt = "pin" | "name" | "spiel";

const kein = () => () => {};

/** Tarayıcı deposundan ilkel değer (yalnızca istemcide; sunucuda null → hidrasyon uyumlu). */
function useGespeichert<T extends string | boolean>(lese: () => T): T | null {
  return useSyncExternalStore(kein, lese, () => null);
}

export function SpielView() {
  const t = useTranslations("quiz.spiel");
  const params = useSearchParams();
  const router = useRouter();
  const urlPin = (params.get("pin") ?? "").replace(/\D/g, "").slice(0, 6);

  // Bu cihazda bu PIN'e zaten katılınmışsa (sayfa yenilendi) doğrudan oyuna dön.
  const dabei = useGespeichert(() => urlPin.length === 6 && lesen<Gespeichert>(sitzungKey(urlPin)) != null);
  const gespeicherterName = useGespeichert(() => lesen<string>(NAME_KEY) ?? "");
  const [pin, setPin] = useState(urlPin);
  const [gewaehlterSchritt, setSchritt] = useState<Schritt | null>(null);
  const [eigenerName, setName] = useState<string | null>(null);
  const name = eigenerName ?? gespeicherterName ?? "";
  const schritt: Schritt | null =
    gewaehlterSchritt ?? (dabei == null ? null : dabei ? "spiel" : urlPin.length === 6 ? "name" : "pin");
  const [fehler, setFehler] = useState<string | null>(null);

  const zuruecksetzen = useCallback(() => {
    setSchritt("pin");
    setPin("");
    setFehler(null);
    router.replace("/quiz", { scroll: false });
  }, [router]);

  if (schritt == null) return <Loading />;

  if (schritt === "spiel") {
    return (
      <Spiel
        pin={pin}
        name={name}
        onJoinFehler={(code) => {
          setFehler(code);
          setSchritt(code === "QUIZ_OVER" ? "pin" : "name");
        }}
        onNeu={zuruecksetzen}
      />
    );
  }

  return (
    <Huelle>
      <div className="flex flex-col gap-2 text-center">
        <h1 className="font-heading text-3xl font-semibold tracking-[-0.4px]">{t("titel")}</h1>
        <p className="text-muted-foreground">{t("untertitel")}</p>
      </div>
      {schritt === "pin" ? (
        <PinForm
          initial={pin}
          fehler={fehler}
          onOk={(p) => {
            setPin(p);
            setFehler(null);
            setSchritt("name");
          }}
        />
      ) : (
        <NameForm
          pin={pin}
          name={name}
          setName={setName}
          fehler={fehler}
          onOk={(final) => {
            setName(final);
            schreiben(NAME_KEY, final);
            setFehler(null);
            setSchritt("spiel");
            // Sayfa yenilenirse aynı oyuna dönülsün diye PIN adreste kalır.
            router.replace(`/quiz?pin=${pin}`, { scroll: false });
          }}
          onAnderePin={zuruecksetzen}
        />
      )}
    </Huelle>
  );
}

function Huelle({ children }: { children: React.ReactNode }) {
  return (
    <main className="mx-auto flex min-h-dvh w-full max-w-md flex-col justify-center gap-8 px-4 py-8">
      {children}
    </main>
  );
}

function FehlerText({ code }: { code: string | null }) {
  const t = useTranslations("quiz.spiel");
  if (!code) return null;
  return (
    <p role="alert" className="text-sm text-error">
      {t.has(`fehler.${code}`) ? t(`fehler.${code}`) : code === "PIN" ? t("pinFalsch") : t("fehler.unbekannt")}
    </p>
  );
}

function PinForm({ initial, fehler, onOk }: { initial: string; fehler: string | null; onOk: (pin: string) => void }) {
  const t = useTranslations("quiz.spiel");
  const [wert, setWert] = useState(initial);
  const [lokalFehler, setLokalFehler] = useState<string | null>(null);
  const [laedt, setLaedt] = useState(false);

  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={async (e) => {
        e.preventDefault();
        setLaedt(true);
        try {
          await apiFetch(`/api/quiz/live/${wert}`);
          onOk(wert);
        } catch (err) {
          setLokalFehler(err instanceof ApiError && err.status === 404 ? "PIN" : "unbekannt");
        } finally {
          setLaedt(false);
        }
      }}
    >
      <div className="flex flex-col gap-2">
        <Label htmlFor="quiz-pin">{t("pin")}</Label>
        <Input
          id="quiz-pin"
          inputMode="numeric"
          autoComplete="off"
          maxLength={6}
          placeholder={t("pinPlatzhalter")}
          value={wert}
          onChange={(e) => {
            setWert(e.target.value.replace(/\D/g, "").slice(0, 6));
            setLokalFehler(null);
          }}
          className="h-16 text-center font-mono text-3xl tracking-[0.3em]"
          aria-invalid={Boolean(lokalFehler ?? fehler)}
        />
        <FehlerText code={lokalFehler ?? fehler} />
      </div>
      <Button type="submit" size="lg" disabled={wert.length !== 6 || laedt}>
        {t("weiter")}
      </Button>
    </form>
  );
}

function NameForm({
  pin,
  name,
  setName,
  fehler,
  onOk,
  onAnderePin,
}: {
  pin: string;
  name: string;
  setName: (n: string) => void;
  fehler: string | null;
  onOk: (name: string) => void;
  onAnderePin: () => void;
}) {
  const t = useTranslations("quiz.spiel");
  const { data: user } = useCurrentUser();
  // Girişli öğrenciye görünen adı oyun adı olarak önerilir (en çok 20 karakter); misafir boş başlar.
  const [bearbeitet, setBearbeitet] = useState(false);
  const wert = bearbeitet ? name : name || user?.display_name.trim().slice(0, 20) || "";

  return (
    <form
      className="flex flex-col gap-4"
      onSubmit={(e) => {
        e.preventDefault();
        onOk(wert.trim());
      }}
    >
      <p className="text-center text-sm text-muted-foreground">
        {t("pin")}: <span className="font-mono font-semibold text-foreground">{pin}</span>
      </p>
      <div className="flex flex-col gap-2">
        <Label htmlFor="quiz-name">{t("name")}</Label>
        <Input
          id="quiz-name"
          autoComplete="nickname"
          maxLength={20}
          placeholder={t("namePlatzhalter")}
          value={wert}
          onChange={(e) => {
            setBearbeitet(true);
            setName(e.target.value);
          }}
          className="h-14 text-center text-xl"
          aria-invalid={Boolean(fehler)}
          aria-describedby="quiz-name-hinweis"
        />
        <p id="quiz-name-hinweis" className="text-sm text-muted-foreground">
          {t("nameHinweis")}
        </p>
        <FehlerText code={fehler} />
      </div>
      <Button type="submit" size="lg" disabled={!wert.trim()}>
        {t("mitmachen")}
      </Button>
      <Button type="button" variant="ghost" onClick={onAnderePin}>
        {t("anderePin")}
      </Button>
    </form>
  );
}

function Spiel({
  pin,
  name,
  onJoinFehler,
  onNeu,
}: {
  pin: string;
  name: string;
  onJoinFehler: (code: string) => void;
  onNeu: () => void;
}) {
  const t = useTranslations("quiz");
  const [view, setView] = useState<PlayerView | null>(null);
  const [deadline, setDeadline] = useState<number | null>(null);
  const [gewaehlt, setGewaehlt] = useState<{ frage: number; option: string } | null>(null);
  const [ende, setEnde] = useState(false);
  const [fehler, setFehler] = useState<string | null>(null);
  const [beigetreten, setBeigetreten] = useState(false);

  const onMessage = useCallback(
    (msg: ServerMessage) => {
      if (msg.type === "joined") {
        schreiben(sitzungKey(pin), { token: msg.token, nickname: msg.nickname });
        setBeigetreten(true);
      } else if (msg.type === "state" && msg.role === "player") {
        setView(msg);
        setDeadline(msg.state === "question" && msg.question ? Date.now() + msg.question.remaining_ms : null);
        setFehler(null);
      } else if (msg.type === "error") {
        if (!beigetreten) {
          // Katılım reddedildi (ör. ad alınmış): eski token geçersizse unut, forma dön.
          schreiben(sitzungKey(pin), null);
          onJoinFehler(msg.code);
        } else {
          setFehler(msg.code);
        }
      } else if (msg.type === "ended") {
        schreiben(sitzungKey(pin), null);
        setEnde(true);
      }
    },
    [beigetreten, onJoinFehler, pin],
  );

  const { status, closeCode, send } = useLiveSocket(ende ? null : `/api/quiz/live/${pin}/play`, {
    onOpen: (s) => {
      const alt = lesen<Gespeichert>(sitzungKey(pin));
      s({ type: "join", nickname: alt?.nickname ?? name.trim(), token: alt?.token });
    },
    onMessage,
  });

  if (ende || closeCode === CLOSE.ENDED || closeCode === CLOSE.NOT_FOUND) {
    const vorbei = ende || closeCode === CLOSE.ENDED;
    return (
      <Huelle>
        <div role="status" className="flex flex-col items-center gap-3 text-center">
          <h1 className="font-heading text-2xl font-semibold">
            {vorbei ? t("live.beendet.titel") : t("spiel.pinFalsch")}
          </h1>
          {vorbei && view && (
            <p className="text-lg">
              {t("spiel.deinPlatz", { rank: view.rank, total: view.players })} · {t("live.punkte", { n: view.score })}
            </p>
          )}
          {vorbei && <p className="text-muted-foreground">{t("live.beendet.text")}</p>}
        </div>
        <Button
          size="lg"
          onClick={() => {
            schreiben(sitzungKey(pin), null);
            onNeu();
          }}
        >
          {t("spiel.nochmal")}
        </Button>
      </Huelle>
    );
  }

  if (!view) {
    return (
      <Huelle>
        <p role="status" className="text-center text-muted-foreground">
          {status === "reconnecting" ? t("live.wiederverbinden") : t("live.verbinden")}
        </p>
        <Loading />
      </Huelle>
    );
  }

  const q = view.question;
  const frageIndex = q?.index ?? -1;
  const meineWahl = view.my_option ?? (gewaehlt?.frage === frageIndex ? gewaehlt.option : null);

  return (
    <div className="mx-auto flex min-h-dvh w-full max-w-md flex-col">
      <header className="flex items-center justify-between gap-3 border-b bg-surface px-4 py-3">
        <p className="truncate font-semibold">{view.nickname}</p>
        <p className="shrink-0 font-mono text-sm font-semibold tabular-nums">{t("live.punkte", { n: view.score })}</p>
      </header>
      {status === "reconnecting" && (
        <p role="status" className="bg-warning-subtle px-4 py-2 text-center text-sm">
          {t("live.wiederverbinden")}
        </p>
      )}
      <main className="flex flex-1 flex-col gap-5 px-4 py-5">
        {view.state === "lobby" && (
          <div className="flex flex-1 flex-col items-center justify-center gap-3 text-center">
            <h1 className="font-heading text-2xl font-semibold">{t("spiel.dabei", { name: view.nickname })}</h1>
            <p className="text-muted-foreground">{t("spiel.warten")}</p>
            <p className="text-sm text-muted-foreground">{t("tafel.spieler", { n: view.players })}</p>
          </div>
        )}

        {view.state === "question" && q && (
          <>
            <FrageKopf q={q} deadline={deadline} />
            {view.answered || meineWahl ? (
              <div role="status" className="flex flex-1 flex-col items-center justify-center gap-3 text-center">
                <CheckCircle2 aria-hidden className="size-12 text-primary" />
                <p className="text-xl font-semibold">{t("spiel.antwortGesendet")}</p>
                {meineWahl && (
                  <p className="text-muted-foreground">{q.options.find((o) => o.id === meineWahl)?.text}</p>
                )}
                <p className="text-sm text-muted-foreground">{t("spiel.wartenAufAndere")}</p>
              </div>
            ) : (
              <ul className="flex flex-col gap-3">
                {q.options.map((o, i) => {
                  const s = optionStyle(i);
                  return (
                    <li key={o.id}>
                      <button
                        type="button"
                        className={cn(
                          "flex min-h-16 w-full items-center gap-3 rounded-2xl px-4 py-3 text-left text-lg font-semibold outline-none focus-visible:ring-4 focus-visible:ring-ring/60 active:scale-[0.99]",
                          s.className,
                        )}
                        onClick={() => {
                          setGewaehlt({ frage: q.index, option: o.id });
                          send({ type: "answer", option_id: o.id });
                        }}
                      >
                        <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-white/20 font-mono">
                          {s.letter}
                        </span>
                        <span className="flex-1">{o.text}</span>
                      </button>
                    </li>
                  );
                })}
              </ul>
            )}
          </>
        )}

        {(view.state === "reveal" || view.state === "leaderboard") && (
          <Ergebnis view={view} />
        )}

        {view.state === "podium" && <Endstand view={view} />}

        {fehler && (
          <p role="alert" className="text-center text-sm text-error">
            {t.has(`spiel.fehler.${fehler}`) ? t(`spiel.fehler.${fehler}`) : t("spiel.fehler.unbekannt")}
          </p>
        )}
      </main>
    </div>
  );
}

function FrageKopf({ q, deadline }: { q: NonNullable<PlayerView["question"]>; deadline: number | null }) {
  const t = useTranslations("quiz");
  const sekunden = useSecondsLeft(deadline);
  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center justify-between text-sm text-muted-foreground">
        <span>{t("live.frageVon", { n: q.index + 1, total: q.total })}</span>
        <span
          role="timer"
          className={cn(
            "flex items-center gap-1 font-mono font-semibold tabular-nums",
            sekunden != null && sekunden <= 5 && "text-error",
          )}
        >
          <Clock aria-hidden className="size-4" />
          {t("spiel.zeit", { s: sekunden ?? q.seconds })}
        </span>
      </div>
      <h1 className="text-lg leading-snug font-semibold">{q.prompt}</h1>
    </div>
  );
}

function Ergebnis({ view }: { view: PlayerView }) {
  const t = useTranslations("quiz");
  const q = view.question;
  const richtigText = q?.answer ? q.options.find((o) => o.id === q.answer)?.text : null;
  const ohne = view.correct == null;
  return (
    <div role="status" className="flex flex-1 flex-col items-center justify-center gap-4 text-center">
      <div
        className={cn(
          "flex w-full flex-col items-center gap-2 rounded-3xl px-6 py-8",
          view.correct ? "bg-success-subtle" : "bg-error-subtle",
          ohne && "bg-subtle",
        )}
      >
        {view.correct ? (
          <CheckCircle2 aria-hidden className="size-14 text-success" />
        ) : (
          <XCircle aria-hidden className={cn("size-14", ohne ? "text-muted-foreground" : "text-error")} />
        )}
        <p className="font-heading text-3xl font-semibold">
          {view.correct ? t("spiel.richtig") : ohne ? t("spiel.keineAntwort") : t("spiel.falsch")}
        </p>
        {view.correct && view.points != null && (
          <p className="font-mono text-2xl font-bold tabular-nums">{t("spiel.plus", { n: view.points })}</p>
        )}
      </div>
      {!view.correct && richtigText && <p>{t("spiel.richtigeAntwort", { text: richtigText })}</p>}
      <p className="text-xl font-semibold">{t("spiel.deinPlatz", { rank: view.rank, total: view.players })}</p>
      <p className="text-muted-foreground">{t("spiel.gesamt", { n: view.score })}</p>
    </div>
  );
}

function Endstand({ view }: { view: PlayerView }) {
  const t = useTranslations("quiz");
  return (
    <div className="flex flex-1 flex-col items-center justify-center gap-5 text-center">
      <Trophy aria-hidden className={cn("size-14", view.rank === 1 ? "text-marker-600" : "text-primary")} />
      <div className="flex flex-col gap-1">
        <p className="text-sm text-muted-foreground">{t("spiel.endstand")}</p>
        <h1 className="font-heading text-3xl font-semibold">
          {t("spiel.deinPlatz", { rank: view.rank, total: view.players })}
        </h1>
        <p className="text-lg">{t("live.punkte", { n: view.score })}</p>
      </div>
      {view.podium && view.podium.length > 0 && (
        <ol className="flex w-full flex-col gap-2">
          {view.podium.map((r) => (
            <li
              key={r.nickname}
              className={cn(
                "flex items-center gap-3 rounded-xl border bg-surface px-4 py-3",
                r.nickname === view.nickname && "border-primary bg-primary-subtle",
              )}
            >
              <span className="w-6 font-mono font-bold">{r.rank}.</span>
              <span className="flex-1 truncate text-left font-medium">{r.nickname}</span>
              <span className="font-mono tabular-nums">{r.score}</span>
            </li>
          ))}
        </ol>
      )}
    </div>
  );
}
