"use client";

// Öğretmen: "Live-Quiz" (P12-T01) — quiz listesi ve soru bankasından yeni quiz.
import { ChevronRight, Zap } from "lucide-react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import { useId, useMemo, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";

import { useLehrkraftMe } from "../_lib/lehrkraft";
import { EMPFOHLEN, QUIZ_SEKUNDEN, useKandidaten, useQuizAnlegen, useQuizze, type KandidatFrage } from "../_lib/quiz";

export function QuizListeView() {
  const t = useTranslations("quiz");
  const tl = useTranslations("lehrkraft");
  const me = useLehrkraftMe();
  if (me.isPending) return <Loading />;
  if (me.isError) return <StatusPanel headingLevel="h1" title={tl("fehler")} />;
  if (me.data.forbidden) {
    return <StatusPanel headingLevel="h1" title={tl("keinZugriff.titel")} text={tl("keinZugriff.text")} />;
  }
  return (
    <div className="flex flex-col gap-6">
      <PageTitle eyebrow={tl("eyebrow")} title={t("liste.titel")} subtitle={t("liste.untertitel")} />
      <QuizListe />
      <NeuesQuiz />
    </div>
  );
}

function QuizListe() {
  const t = useTranslations("quiz.liste");
  const { data, isPending, isError } = useQuizze();
  if (isPending) return <Loading />;
  if (isError) return <p className="text-sm text-error">{t("fehler")}</p>;
  if (data.length === 0) return <StatusPanel title={t("leer.titel")} text={t("leer.text")} />;
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {data.map((q) => (
        <li key={q.id}>
          <Link
            href={`/lehrkraft/quiz/${q.id}`}
            className="flex items-center gap-4 rounded-2xl border bg-surface p-5 transition-colors outline-none hover:bg-subtle focus-visible:ring-3 focus-visible:ring-ring/50"
          >
            <Zap aria-hidden className="size-5 text-primary" />
            <div className="flex min-w-0 flex-1 flex-col gap-0.5">
              <span className="truncate text-h3">{q.title}</span>
              <span className="text-sm text-muted-foreground">
                {t("meta", { n: q.question_count, s: q.question_seconds })}
              </span>
            </div>
            <ChevronRight aria-hidden className="size-5 text-muted-foreground" />
          </Link>
        </li>
      ))}
    </ul>
  );
}

function NeuesQuiz() {
  const t = useTranslations("quiz.neu");
  const tf = useTranslations("fertigkeiten");
  const id = useId();
  const router = useRouter();
  const [titel, setTitel] = useState("");
  const [sekunden, setSekunden] = useState(20);
  const [skill, setSkill] = useState("");
  const [auswahl, setAuswahl] = useState<string[]>([]);
  const kandidaten = useKandidaten(skill);
  const kandidatenDaten = kandidaten.data;
  const anlegen = useQuizAnlegen();

  const nachAufgabe = useMemo(() => {
    const groups = new Map<string, { titel: string; meta: string; fragen: KandidatFrage[] }>();
    for (const f of kandidatenDaten ?? []) {
      const g = groups.get(f.task_id) ?? { titel: f.task_title, meta: `${tf(f.skill as "lesen")} · ${f.level}`, fragen: [] };
      g.fragen.push(f);
      groups.set(f.task_id, g);
    }
    return [...groups.entries()];
  }, [kandidatenDaten, tf]);

  function toggle(key: string) {
    setAuswahl((a) => (a.includes(key) ? a.filter((k) => k !== key) : a.length >= EMPFOHLEN.limit ? a : [...a, key]));
  }

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!titel.trim() || auswahl.length === 0) return;
    anlegen.mutate(
      { title: titel.trim(), question_seconds: sekunden, question_keys: auswahl },
      { onSuccess: (q) => router.push(`/lehrkraft/quiz/${q.id}`) },
    );
  }

  const hinweis =
    auswahl.length === 0
      ? t("auswahlLeer")
      : auswahl.length < EMPFOHLEN.min || auswahl.length > EMPFOHLEN.max
        ? t("auswahlEmpfehlung", { n: auswahl.length, min: EMPFOHLEN.min, max: EMPFOHLEN.max })
        : t("auswahlOk", { n: auswahl.length });

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-7">
      <h2 className="text-h3">{t("titel")}</h2>
      <div className="grid gap-4 sm:grid-cols-3">
        <div className="flex flex-col gap-1.5 sm:col-span-2">
          <Label htmlFor={`${id}-titel`}>{t("name")}</Label>
          <Input
            id={`${id}-titel`}
            value={titel}
            maxLength={150}
            placeholder={t("namePlatzhalter")}
            onChange={(e) => setTitel(e.target.value)}
          />
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor={`${id}-sek`}>{t("sekunden")}</Label>
          <NativeSelect id={`${id}-sek`} value={sekunden} onChange={(e) => setSekunden(Number(e.target.value))}>
            {QUIZ_SEKUNDEN.map((s) => (
              <option key={s} value={s}>
                {t("sekundenWert", { s })}
              </option>
            ))}
          </NativeSelect>
        </div>
      </div>
      <fieldset className="flex flex-col gap-3">
        <legend className="mb-2 text-label-s text-muted-foreground">{t("fragenWaehlen")}</legend>
        <div className="flex flex-wrap items-center gap-3">
          <Label htmlFor={`${id}-skill`} className="text-sm">
            {t("filter")}
          </Label>
          <NativeSelect id={`${id}-skill`} value={skill} onChange={(e) => setSkill(e.target.value)} className="w-auto">
            <option value="">{t("alle")}</option>
            {(["lesen", "hoeren", "wortschatz", "grammatik"] as const).map((s) => (
              <option key={s} value={s}>
                {tf(s)}
              </option>
            ))}
          </NativeSelect>
          <span role="status" className="text-sm text-muted-foreground">
            {hinweis}
          </span>
        </div>
        {kandidaten.isPending ? (
          <Loading />
        ) : nachAufgabe.length === 0 ? (
          <p className="text-sm text-muted-foreground">{t("keineFragen")}</p>
        ) : (
          <div className="flex max-h-[28rem] flex-col gap-4 overflow-y-auto rounded-xl border p-3">
            {nachAufgabe.map(([taskId, g]) => (
              <div key={taskId} className="flex flex-col gap-1.5">
                <p className="text-sm font-semibold">
                  {g.titel} <span className="font-normal text-muted-foreground">· {g.meta}</span>
                </p>
                {g.fragen.map((f) => (
                  <label key={f.key} className="flex cursor-pointer items-start gap-2.5 rounded-lg px-2 py-1.5 text-sm hover:bg-subtle">
                    <input
                      type="checkbox"
                      className="mt-1 accent-primary"
                      checked={auswahl.includes(f.key)}
                      onChange={() => toggle(f.key)}
                    />
                    <span className="flex flex-col gap-0.5">
                      <span>{f.prompt}</span>
                      <span className="text-xs text-muted-foreground">
                        {f.options.map((o) => o.text).join(" · ")}
                      </span>
                    </span>
                  </label>
                ))}
              </div>
            ))}
          </div>
        )}
      </fieldset>
      <div className="flex flex-wrap items-center gap-3">
        <Button type="submit" disabled={!titel.trim() || auswahl.length === 0 || anlegen.isPending}>
          {t("anlegen")}
        </Button>
        {anlegen.isError && (
          <p role="alert" className="text-sm text-error">
            {t("fehler")}
          </p>
        )}
      </div>
    </form>
  );
}
