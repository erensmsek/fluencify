"use client";

// Öğretmen: sınıf sayfasındaki "Hausaufgaben" bölümü (P08-T04). Görev veya sınav seti seçilir,
// mod ve son tarih belirlenir. Liste: kaç öğrencinin tamamladığı.
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useId, useMemo, useState } from "react";

import { Loading } from "@/components/common/loading";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { NativeSelect } from "@/components/ui/native-select";
import { useExamSets } from "@/lib/exams";
import { useTasks } from "@/lib/tasks";

import {
  formatDatum,
  useHausaufgabeLoeschen,
  useHausaufgaben,
  useHausaufgabeZuweisen,
  type Hausaufgabe,
} from "../_lib/lehrkraft";

export function HausaufgabenLehrkraft({ classId }: { classId: string }) {
  const t = useTranslations("lehrkraft.hausaufgaben");
  const liste = useHausaufgaben(classId);
  return (
    <section aria-labelledby="ha-titel" className="flex flex-col gap-3">
      <h2 id="ha-titel" className="text-h3">
        {t("titel")}
      </h2>
      <ZuweisenForm classId={classId} />
      {liste.isPending ? (
        <Loading />
      ) : liste.isError ? (
        <p className="text-sm text-error">{t("ladefehler")}</p>
      ) : liste.data.length === 0 ? (
        <p className="text-sm text-muted-foreground">{t("keine")}</p>
      ) : (
        <ul className="flex flex-col divide-y rounded-2xl border bg-surface">
          {liste.data.map((h) => (
            <HausaufgabeZeile key={h.id} h={h} classId={classId} />
          ))}
        </ul>
      )}
    </section>
  );
}

function HausaufgabeZeile({ h, classId }: { h: Hausaufgabe; classId: string }) {
  const t = useTranslations("lehrkraft.hausaufgaben");
  const loeschen = useHausaufgabeLoeschen(classId);
  const [bestaetigen, setBestaetigen] = useState(false);
  const frist = formatDatum(h.due_at);
  return (
    <li className="flex flex-wrap items-center gap-3 px-5 py-3.5">
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <span className="font-medium">{h.title}</span>
        <span className="text-sm text-muted-foreground">
          {h.target.kind === "exam_set" ? t("artPruefungssatz") : t(`modus.${h.mode}`)}
          {" · "}
          {frist ? t("frist", { datum: frist }) : t("ohneFrist")}
        </span>
      </div>
      <span className="text-sm font-semibold tabular-nums" aria-label={t("erledigtAria", { n: h.done_count, von: h.member_count })}>
        {t("erledigtZahl", { n: h.done_count, von: h.member_count })}
      </span>
      <Link
        href={`/lehrkraft/hausaufgaben/${h.id}`}
        className="text-sm font-medium text-primary underline-offset-4 hover:underline"
      >
        {t("ergebnisse")}
      </Link>
      {bestaetigen ? (
        <div className="flex gap-2">
          <Button size="sm" variant="outline" className="text-error" disabled={loeschen.isPending} onClick={() => loeschen.mutate(h.id)}>
            {t("wirklichLoeschen")}
          </Button>
          <Button size="sm" variant="ghost" onClick={() => setBestaetigen(false)}>
            {t("abbrechen")}
          </Button>
        </div>
      ) : (
        <Button size="sm" variant="ghost" aria-label={t("loeschenAria", { titel: h.title })} onClick={() => setBestaetigen(true)}>
          {t("loeschen")}
        </Button>
      )}
    </li>
  );
}

type Art = "task" | "exam_set";

function ZuweisenForm({ classId }: { classId: string }) {
  const t = useTranslations("lehrkraft.hausaufgaben");
  const tf = useTranslations("fertigkeiten");
  const id = useId();
  const tasks = useTasks({});
  const sets = useExamSets();
  const zuweisen = useHausaufgabeZuweisen(classId);
  const [art, setArt] = useState<Art>("task");
  const [ziel, setZiel] = useState("");
  const [modus, setModus] = useState<"practice" | "exam">("practice");
  const [titel, setTitel] = useState("");
  const [frist, setFrist] = useState("");

  const optionen = useMemo(() => {
    if (art === "exam_set") return (sets.data ?? []).map((s) => ({ id: s.id, label: s.title }));
    return (tasks.data?.items ?? []).map((x) => ({
      id: x.id,
      label: `${x.title} · ${tf(x.skill as "lesen")} · ${x.level}`,
    }));
  }, [art, sets.data, tasks.data, tf]);

  const fristIso = frist ? new Date(frist).toISOString() : undefined;
  const fristInVergangenheit = fristIso !== undefined && new Date(fristIso) <= new Date();

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!ziel || fristInVergangenheit) return;
    zuweisen.mutate(
      {
        ...(art === "task" ? { task_id: ziel, mode: modus } : { exam_set_id: ziel, mode: "exam" as const }),
        title: titel.trim() || undefined,
        due_at: fristIso,
      },
      {
        onSuccess: () => {
          setZiel("");
          setTitel("");
          setFrist("");
        },
      },
    );
  }

  return (
    <form onSubmit={submit} noValidate className="flex flex-col gap-4 rounded-2xl border bg-surface p-5">
      <p className="text-label-s text-muted-foreground">{t("zuweisenTitel")}</p>
      <div className="grid gap-4 sm:grid-cols-2">
        <div className="flex flex-col gap-1.5">
          <Label htmlFor={`${id}-art`}>{t("art")}</Label>
          <NativeSelect
            id={`${id}-art`}
            value={art}
            onChange={(e) => {
              setArt(e.target.value as Art);
              setZiel("");
            }}
          >
            <option value="task">{t("artAufgabe")}</option>
            <option value="exam_set">{t("artPruefungssatz")}</option>
          </NativeSelect>
        </div>
        <div className="flex flex-col gap-1.5">
          <Label htmlFor={`${id}-ziel`}>{art === "task" ? t("aufgabe") : t("pruefungssatz")}</Label>
          <NativeSelect id={`${id}-ziel`} value={ziel} onChange={(e) => setZiel(e.target.value)}>
            <option value="">{t("bitteWaehlen")}</option>
            {optionen.map((o) => (
              <option key={o.id} value={o.id}>
                {o.label}
              </option>
            ))}
          </NativeSelect>
        </div>
        {art === "task" && (
          <div className="flex flex-col gap-1.5">
            <Label htmlFor={`${id}-modus`}>{t("modusLabel")}</Label>
            <NativeSelect id={`${id}-modus`} value={modus} onChange={(e) => setModus(e.target.value as "practice" | "exam")}>
              <option value="practice">{t("modus.practice")}</option>
              <option value="exam">{t("modus.exam")}</option>
            </NativeSelect>
          </div>
        )}
        <div className="flex flex-col gap-1.5">
          <Label htmlFor={`${id}-frist`}>{t("fristLabel")}</Label>
          <Input
            id={`${id}-frist`}
            type="datetime-local"
            value={frist}
            aria-invalid={fristInVergangenheit || undefined}
            aria-describedby={fristInVergangenheit ? `${id}-frist-fehler` : undefined}
            onChange={(e) => setFrist(e.target.value)}
          />
          {fristInVergangenheit && (
            <p id={`${id}-frist-fehler`} className="text-xs text-error">
              {t("fristVergangen")}
            </p>
          )}
        </div>
        <div className="flex flex-col gap-1.5 sm:col-span-2">
          <Label htmlFor={`${id}-titel`}>{t("titelLabel")}</Label>
          <Input
            id={`${id}-titel`}
            value={titel}
            maxLength={150}
            placeholder={t("titelPlatzhalter")}
            onChange={(e) => setTitel(e.target.value)}
          />
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-3">
        <Button type="submit" disabled={!ziel || fristInVergangenheit || zuweisen.isPending}>
          {t("zuweisen")}
        </Button>
        {zuweisen.isError && (
          <p role="alert" className="text-sm text-error">
            {t("zuweisenFehler")}
          </p>
        )}
        {zuweisen.isSuccess && (
          <p role="status" className="text-sm text-success">
            {t("zugewiesen")}
          </p>
        )}
      </div>
    </form>
  );
}
