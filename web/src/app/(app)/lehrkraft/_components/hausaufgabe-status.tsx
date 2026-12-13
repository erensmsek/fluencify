"use client";

import { useTranslations } from "next-intl";

import { cn } from "@/lib/utils";

import type { HausaufgabeStatus } from "../_lib/lehrkraft";

const STYLE: Record<HausaufgabeStatus, string> = {
  offen: "bg-primary-subtle text-primary",
  ueberfaellig: "bg-error-subtle text-error",
  erledigt: "bg-success-subtle text-success",
  verspaetet: "bg-warning-subtle text-warning",
  in_bewertung: "bg-marker-subtle text-foreground",
  bewertung_fehler: "bg-error-subtle text-error",
};

export function HausaufgabeStatusBadge({ status }: { status: HausaufgabeStatus }) {
  const t = useTranslations("lehrkraft.hausaufgaben.status");
  return (
    <span className={cn("rounded-md px-2 py-0.5 text-xs font-semibold whitespace-nowrap", STYLE[status])}>
      {t(status)}
    </span>
  );
}
