"use client";

import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button, buttonVariants } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { ApiError } from "@/lib/api";

import { useKlasseBeitreten, useMeineKlassen } from "../_lib/lehrkraft";

/** Öğrenci: "Klasse beitreten" (P08-T02). /klassen/beitreten?code=ABC123 ile kod hazır gelir. */
export function KlasseBeitretenView() {
  const t = useTranslations("lehrkraft.beitreten");
  const id = useId();
  const params = useSearchParams();
  const [code, setCode] = useState(() => params.get("code") ?? "");
  const join = useKlasseBeitreten();
  const meine = useMeineKlassen();

  const fehler =
    join.error instanceof ApiError
      ? ({ CLASS_CODE_INVALID: "ungueltig", ALREADY_MEMBER: "schonMitglied", OWN_CLASS: "eigeneKlasse" } as const)[
          join.error.code as "CLASS_CODE_INVALID" | "ALREADY_MEMBER" | "OWN_CLASS"
        ] ?? "fehler"
      : join.error
        ? "fehler"
        : null;

  if (join.isSuccess) {
    return (
      <StatusPanel
        headingLevel="h1"
        title={t("erfolg.titel", { name: join.data.name })}
        text={t("erfolg.text", { lehrkraft: join.data.teacher_name })}
      >
        <div className="flex flex-wrap justify-center gap-2">
          <Link href="/klassen" className={buttonVariants()}>
            {t("zuDenHausaufgaben")}
          </Link>
          <Link href="/dashboard" className={buttonVariants({ variant: "outline" })}>
            {t("zumDashboard")}
          </Link>
        </div>
      </StatusPanel>
    );
  }

  return (
    <div className="flex max-w-xl flex-col gap-6">
      <PageTitle title={t("titel")} subtitle={t("text")} />
      <form
        noValidate
        onSubmit={(e) => {
          e.preventDefault();
          if (code.trim()) join.mutate(code);
        }}
        className="flex flex-col gap-3 rounded-2xl border bg-surface p-5"
      >
        <Label htmlFor={`${id}-code`}>{t("code")}</Label>
        <Input
          id={`${id}-code`}
          value={code}
          autoComplete="off"
          autoCapitalize="characters"
          maxLength={20}
          className="font-mono text-lg tracking-widest uppercase"
          aria-invalid={fehler === "ungueltig" || undefined}
          aria-describedby={fehler ? `${id}-fehler` : undefined}
          onChange={(e) => setCode(e.target.value)}
        />
        {fehler && (
          <p id={`${id}-fehler`} role="alert" className="text-sm text-error">
            {t(`fehlermeldung.${fehler}`)}
          </p>
        )}
        {fehler === "schonMitglied" && (
          <Link href="/klassen" className={buttonVariants({ variant: "outline" })}>
            {t("zuDenHausaufgaben")}
          </Link>
        )}
        <Button type="submit" disabled={!code.trim() || join.isPending}>
          {t("absenden")}
        </Button>
      </form>
      {meine.data && meine.data.length > 0 && (
        <section aria-labelledby={`${id}-meine`} className="flex flex-col gap-2">
          <h2 id={`${id}-meine`} className="text-label-s text-muted-foreground">
            {t("meineKlassen")}
          </h2>
          <ul className="flex flex-col gap-1 text-sm">
            {meine.data.map((k) => (
              <li key={k.id}>
                {k.name} <span className="text-muted-foreground">· {k.teacher_name}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
