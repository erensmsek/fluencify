"use client";

import { Lightbulb, Timer, X } from "lucide-react";
import { useTranslations } from "next-intl";
import { useState } from "react";

import { Loading } from "@/components/common/loading";
import { Button } from "@/components/ui/button";
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { useStrategy } from "@/lib/tasks";

/** Görev tipinin strateji kartını yan panelde gösterir (P02-T08). */
export function StrategySheet({ strategyId }: { strategyId: string }) {
  const t = useTranslations("aufgabe");
  const [open, setOpen] = useState(false);
  const { data, isPending, isError } = useStrategy(strategyId, open);

  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger render={<Button variant="outline" className="h-[38px] rounded-[10px] pr-4 pl-3.5 [&_svg]:size-4" />}>
        <Lightbulb />
        {t("strategie")}
      </SheetTrigger>
      {/* Figma 30:368 · SheetContent */}
      <SheetContent className="w-full gap-0 overflow-y-auto bg-surface shadow-[-8px_0_32px_0_rgb(18_20_31/0.18)] sm:max-w-md">
        <SheetHeader className="gap-1.5 px-6 pt-7 pb-0 pr-12 md:px-8">
          <p className="inline-flex items-center gap-1.5 text-[11px] font-semibold tracking-[1px] text-primary uppercase">
            <Lightbulb aria-hidden className="size-3.5" />
            {t("strategie")}
          </p>
          <SheetTitle className="font-heading text-2xl leading-tight font-bold tracking-[-0.4px]">
            {data?.title ?? t("strategie")}
          </SheetTitle>
        </SheetHeader>
        <div className="flex flex-col gap-6 px-6 pt-6 pb-8 text-sm leading-[21px] md:px-8">
          {isPending ? (
            <Loading />
          ) : isError ? (
            <p className="text-muted-foreground">{t("strategieKarte.fehlt")}</p>
          ) : (
            <>
              <Section title={t("strategieKarte.ziel")}>
                <p className="border-l-3 border-marker py-0.5 pl-3.5">{data.ziel}</p>
              </Section>
              <Section title={t("strategieKarte.schritte")}>
                <ol className="flex flex-col gap-2">
                  {data.schritte.map((s, i) => (
                    <li key={s} className="flex items-start gap-2.5">
                      <span
                        aria-hidden
                        className="mt-px inline-flex size-[22px] shrink-0 items-center justify-center rounded-full bg-primary-subtle text-xs font-semibold text-primary"
                      >
                        {i + 1}
                      </span>
                      <span className="flex-1">{s}</span>
                    </li>
                  ))}
                </ol>
              </Section>
              {data.typische_fehler.length > 0 && (
                <Section title={t("strategieKarte.typischeFehler")}>
                  <ul className="flex flex-col gap-2">
                    {data.typische_fehler.map((s) => (
                      <li key={s} className="flex items-start gap-2.5">
                        <X aria-hidden className="mt-0.5 size-4 shrink-0 text-error" />
                        <span className="flex-1">{s}</span>
                      </li>
                    ))}
                  </ul>
                </Section>
              )}
              {data.zeitmanagement && (
                <Section title={t("strategieKarte.zeitmanagement")}>
                  <p className="flex items-start gap-2.5 rounded-[10px] bg-subtle px-3.5 py-3">
                    <Timer aria-hidden className="mt-0.5 size-4 shrink-0 text-muted-foreground" />
                    <span className="flex-1">{data.zeitmanagement}</span>
                  </p>
                </Section>
              )}
              {data.redemittel.length > 0 && (
                <Section title={t("strategieKarte.redemittel")}>
                  <ul className="flex flex-col gap-1.5">
                    {data.redemittel.map((s) => (
                      <li key={s} className="rounded-lg bg-marker-subtle px-3 py-1.5">
                        {s}
                      </li>
                    ))}
                  </ul>
                </Section>
              )}
            </>
          )}
        </div>
      </SheetContent>
    </Sheet>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="flex flex-col gap-2">
      <h3 className="font-semibold">{title}</h3>
      {children}
    </section>
  );
}
