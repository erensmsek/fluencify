"use client";

import { CheckCircle2, Search } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { LevelBadge } from "@/components/ui/level-badge";
import { cn } from "@/lib/utils";

import { useErklaerungen, type ListItem } from "./erklaerungen-api";
import { CATEGORIES, LEVELS } from "./erklaerungen-core";

/** /erklaerungen (P22-T04): seviye ve kategori sekmeleri, arama, kart listesi. */
export function ErklaerungenList() {
  const t = useTranslations("erklaerungen");
  const [level, setLevel] = useState("");
  const [category, setCategory] = useState("");
  const [q, setQ] = useState("");
  const list = useErklaerungen({ level, category, q });
  const filtered = Boolean(level || category || q.trim());

  return (
    <div className="flex flex-col gap-8">
      <PageTitle title={t("liste.titel")} subtitle={t("liste.untertitel")} />

      <div className="flex flex-col gap-4">
        <Tabs
          label={t("liste.niveau")}
          value={level}
          onChange={setLevel}
          options={[{ value: "", label: t("liste.alle") }, ...LEVELS.map((l) => ({ value: l, label: l }))]}
        />
        <Tabs
          label={t("liste.kategorie")}
          value={category}
          onChange={setCategory}
          options={[
            { value: "", label: t("liste.alle") },
            ...CATEGORIES.map((c) => ({ value: c, label: t(`kategorie.${c}`) })),
          ]}
        />
        <label className="relative max-w-md">
          <span className="sr-only">{t("liste.suche")}</span>
          <Search aria-hidden className="pointer-events-none absolute top-1/2 left-3 size-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={t("liste.suchePlatzhalter")}
            className="pl-9"
          />
        </label>
      </div>

      {list.isPending ? (
        <Loading />
      ) : list.isError ? (
        <StatusPanel title={t("liste.ladefehler")} />
      ) : list.data.length === 0 ? (
        <StatusPanel title={t("liste.leerTitel")} text={t("liste.leerText")}>
          {filtered && (
            <Button
              variant="outline"
              onClick={() => {
                setLevel("");
                setCategory("");
                setQ("");
              }}
            >
              {t("liste.zuruecksetzen")}
            </Button>
          )}
        </StatusPanel>
      ) : (
        <>
          <p className="-mt-4 text-sm text-muted-foreground" aria-live="polite">
            {t("liste.anzahl", { n: list.data.length })}
          </p>
          <ul className="grid gap-4 md:grid-cols-2">
            {list.data.map((e) => (
              <Card key={e.id} item={e} />
            ))}
          </ul>
        </>
      )}
    </div>
  );
}

function Tabs({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
}) {
  return (
    <div role="group" aria-label={label} className="flex flex-wrap items-center gap-2">
      <span className="mr-1 text-[13px] text-muted-foreground">{label}</span>
      {options.map((o) => (
        <button
          key={o.value || "alle"}
          type="button"
          aria-pressed={value === o.value}
          onClick={() => onChange(o.value)}
          className={cn(
            "rounded-full border px-3 py-1 text-sm transition-colors outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
            value === o.value
              ? "border-primary bg-primary text-primary-foreground"
              : "border-border-strong bg-surface hover:bg-subtle",
          )}
        >
          {o.label}
        </button>
      ))}
    </div>
  );
}

function Card({ item }: { item: ListItem }) {
  const t = useTranslations("erklaerungen");
  return (
    <li>
      <Link
        href={`/erklaerungen/${item.id}`}
        className="flex h-full flex-col gap-3 rounded-xl bg-card p-5 ring-1 ring-border transition-shadow outline-none hover:ring-primary focus-visible:ring-3 focus-visible:ring-ring/50"
      >
        <div className="flex items-center gap-2">
          <LevelBadge level={item.level} size="sm" />
          <span className="rounded-md bg-subtle px-2 py-0.5 text-xs font-medium">{t(`kategorie.${item.category}`)}</span>
          {item.viewed && (
            <span className="ml-auto inline-flex items-center gap-1 text-xs text-muted-foreground">
              <CheckCircle2 aria-hidden className="size-3.5 text-success" />
              {item.check_total != null
                ? t("liste.kontrolle", { correct: item.check_correct ?? 0, total: item.check_total })
                : t("liste.gelesen")}
            </span>
          )}
        </div>
        <h2 className="font-heading text-lg font-semibold">{item.title}</h2>
        <p className="text-sm text-muted-foreground">{item.summary}</p>
      </Link>
    </li>
  );
}
