"use client";

import { Copy, RefreshCw } from "lucide-react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { StatusPanel } from "@/components/common/status-panel";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { ApiError } from "@/lib/api";

import { beitrittsLink, klassenApi, useKlasse, useKlasseMutation, type KlasseDetail } from "../_lib/lehrkraft";
import { HausaufgabenLehrkraft } from "./hausaufgaben-lehrkraft";

/** Sınıf ayrıntısı (P08-T02): katılım kodu, yeni kod, üye listesi. */
export function KlasseDetailView() {
  const t = useTranslations("lehrkraft");
  const { id } = useParams<{ id: string }>();
  const { data, isPending, error } = useKlasse(id);

  if (isPending) return <Loading />;
  if (error) {
    const status = error instanceof ApiError ? error.status : 0;
    const key = status === 404 ? "nichtGefunden" : status === 403 ? "keinZugriff" : null;
    return (
      <div className="flex flex-col gap-6">
        <ZurueckLink />
        <StatusPanel headingLevel="h1" title={key ? t(`${key}.titel`) : t("fehler")} text={key ? t(`${key}.text`) : undefined} />
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-6">
      <ZurueckLink />
      <PageTitle eyebrow={t("klasse.eyebrow")} title={data.name} />
      <CodeKarte klasse={data} />
      <HausaufgabenLehrkraft classId={data.id} />
      <MitgliederListe klasse={data} />
    </div>
  );
}

function ZurueckLink() {
  const t = useTranslations("lehrkraft");
  return (
    <Link href="/lehrkraft" className="text-sm font-medium text-primary underline-offset-4 hover:underline">
      ← {t("klasse.zurueck")}
    </Link>
  );
}

function CodeKarte({ klasse }: { klasse: KlasseDetail }) {
  const t = useTranslations("lehrkraft");
  const newCode = useKlasseMutation(klassenApi.newCode);
  const [kopiert, setKopiert] = useState(false);
  const link = beitrittsLink(klasse.join_code);

  async function copy() {
    try {
      await navigator.clipboard.writeText(link);
      setKopiert(true);
      window.setTimeout(() => setKopiert(false), 2000);
    } catch {
      setKopiert(false);
    }
  }

  return (
    <section aria-labelledby="code-titel" className="flex flex-col gap-4 rounded-2xl border bg-surface p-5 md:p-7">
      <div className="flex flex-col gap-1">
        <h2 id="code-titel" className="text-h3">
          {t("klasse.codeTitel")}
        </h2>
        <p className="text-sm text-muted-foreground">{t("klasse.codeText")}</p>
      </div>
      <p
        aria-label={t("klasse.codeAria", { code: klasse.join_code.split("").join(" ") })}
        className="font-mono text-4xl font-bold tracking-[0.3em] text-primary md:text-5xl"
      >
        {klasse.join_code}
      </p>
      <p className="text-sm break-all text-muted-foreground">{link}</p>
      <div className="flex flex-wrap gap-2">
        <Button variant="outline" onClick={copy}>
          <Copy />
          {kopiert ? t("klasse.kopiert") : t("klasse.linkKopieren")}
        </Button>
        <Button variant="ghost" onClick={() => newCode.mutate(klasse.id)} disabled={newCode.isPending}>
          <RefreshCw />
          {t("klasse.neuerCode")}
        </Button>
      </div>
      <p className="text-xs text-muted-foreground">{t("klasse.neuerCodeHinweis")}</p>
    </section>
  );
}

function MitgliederListe({ klasse }: { klasse: KlasseDetail }) {
  const t = useTranslations("lehrkraft");
  const remove = useKlasseMutation(async (args: { id: string; userId: string }) => {
    await klassenApi.removeMember(args);
  });
  const [bestaetigen, setBestaetigen] = useState<string | null>(null);

  return (
    <section aria-labelledby="mitglieder-titel" className="flex flex-col gap-3">
      <h2 id="mitglieder-titel" className="text-h3">
        {t("klasse.mitgliederTitel", { n: klasse.members.length })}
      </h2>
      {klasse.members.length === 0 ? (
        <StatusPanel title={t("klasse.keineMitglieder.titel")} text={t("klasse.keineMitglieder.text")} />
      ) : (
        <ul className="flex flex-col divide-y rounded-2xl border bg-surface">
          {klasse.members.map((m) => (
            <li key={m.user_id} className="flex flex-wrap items-center gap-3 px-5 py-3.5">
              <div className="flex min-w-0 flex-1 flex-col">
                <span className="font-medium">{m.display_name}</span>
                <span className="truncate text-sm text-muted-foreground">{m.email}</span>
              </div>
              {bestaetigen === m.user_id ? (
                <div className="flex gap-2">
                  <Button
                    size="sm"
                    variant="outline"
                    className="text-error"
                    disabled={remove.isPending}
                    onClick={() =>
                      remove.mutate({ id: klasse.id, userId: m.user_id }, { onSuccess: () => setBestaetigen(null) })
                    }
                  >
                    {t("klasse.wirklichEntfernen")}
                  </Button>
                  <Button size="sm" variant="ghost" onClick={() => setBestaetigen(null)}>
                    {t("klasse.abbrechen")}
                  </Button>
                </div>
              ) : (
                <Button
                  size="sm"
                  variant="ghost"
                  aria-label={t("klasse.entfernenAria", { name: m.display_name })}
                  onClick={() => setBestaetigen(m.user_id)}
                >
                  {t("klasse.entfernen")}
                </Button>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
