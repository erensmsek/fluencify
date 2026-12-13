"use client";

import { ChevronRight, Users, Zap } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

import { klassenApi, useKlassen, useKlasseMutation, useLehrkraftMe, type Klasse } from "../_lib/lehrkraft";
import { LaufendeQuizze } from "./laufende-quizze";

/** "Meine Klassen" (P08-T01/T02): sınıf listesi ve yeni sınıf formu. */
export function LehrkraftView() {
  const t = useTranslations("lehrkraft");
  const { data, isPending, isError } = useLehrkraftMe();

  if (isPending) return <Loading />;
  if (isError) return <StatusPanel headingLevel="h1" title={t("fehler")} />;
  if (data.forbidden || !data.me) {
    return <StatusPanel headingLevel="h1" title={t("keinZugriff.titel")} text={t("keinZugriff.text")} />;
  }

  return (
    <div className="flex flex-col gap-6">
      <PageTitle eyebrow={t("eyebrow")} title={t("titel")} subtitle={t("untertitel", { name: data.me.display_name })} />
      <LaufendeQuizze />
      <QuizHinweis />
      <NeueKlasseForm />
      <KlassenListe />
    </div>
  );
}

function KlassenListe() {
  const t = useTranslations("lehrkraft");
  const { data, isPending, isError } = useKlassen();
  if (isPending) return <Loading />;
  if (isError) return <StatusPanel title={t("fehler")} />;
  if (data.length === 0) return <StatusPanel title={t("leer.titel")} text={t("leer.text")} />;
  return (
    <ul className="grid gap-3 sm:grid-cols-2" aria-label={t("klassen.liste")}>
      {data.map((k) => (
        <li key={k.id}>
          <KlasseKarte klasse={k} />
        </li>
      ))}
    </ul>
  );
}

function KlasseKarte({ klasse }: { klasse: Klasse }) {
  const t = useTranslations("lehrkraft");
  return (
    <Link
      href={`/lehrkraft/klassen/${klasse.id}`}
      className="flex items-center gap-4 rounded-2xl border bg-surface p-5 transition-colors outline-none hover:bg-subtle focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <div className="flex min-w-0 flex-1 flex-col gap-1">
        <span className="truncate text-h3">{klasse.name}</span>
        <span className="inline-flex items-center gap-1.5 text-sm text-muted-foreground">
          <Users aria-hidden className="size-4" />
          {t("klassen.mitglieder", { n: klasse.member_count })}
          <span aria-hidden>·</span>
          {t("klassen.code")}{" "}
          <span className="font-mono font-semibold tracking-wider text-foreground">{klasse.join_code}</span>
        </span>
      </div>
      <ChevronRight aria-hidden className="size-5 text-muted-foreground" />
    </Link>
  );
}

function NeueKlasseForm() {
  const t = useTranslations("lehrkraft");
  const id = useId();
  const [name, setName] = useState("");
  const create = useKlasseMutation(klassenApi.create);

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    create.mutate(name.trim(), { onSuccess: () => setName("") });
  }

  return (
    <form
      onSubmit={submit}
      noValidate
      className="flex flex-col gap-3 rounded-2xl border bg-surface p-5 sm:flex-row sm:items-end"
    >
      <div className="flex flex-1 flex-col gap-1.5">
        <Label htmlFor={`${id}-name`}>{t("klassen.neuName")}</Label>
        <Input
          id={`${id}-name`}
          value={name}
          maxLength={100}
          placeholder={t("klassen.neuPlatzhalter")}
          onChange={(e) => setName(e.target.value)}
        />
      </div>
      <Button type="submit" disabled={!name.trim() || create.isPending}>
        {t("klassen.anlegen")}
      </Button>
      {create.isError && (
        <p role="alert" className="text-sm text-error sm:basis-full">
          {t("klassen.anlegenFehler")}
        </p>
      )}
    </form>
  );
}

function QuizHinweis() {
  const t = useTranslations("lehrkraft");
  return (
    <Link
      href="/lehrkraft/quiz"
      className="flex items-center gap-4 rounded-2xl border border-primary/30 bg-primary-subtle p-5 transition-colors outline-none hover:border-primary focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <Zap aria-hidden className="size-6 text-primary" />
      <div className="flex min-w-0 flex-1 flex-col gap-0.5">
        <span className="font-semibold text-primary">{t("quizKarte.titel")}</span>
        <span className="text-sm text-muted-foreground">{t("quizKarte.text")}</span>
      </div>
      <ChevronRight aria-hidden className="size-5 text-primary" />
    </Link>
  );
}
