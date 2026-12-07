"use client";

import { Lightbulb } from "lucide-react";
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
      <SheetTrigger render={<Button variant="outline" />}>
        <Lightbulb />
        {t("strategie")}
      </SheetTrigger>
      <SheetContent className="w-full overflow-y-auto sm:max-w-md">
        <SheetHeader>
          <SheetTitle>{data?.title ?? t("strategie")}</SheetTitle>
        </SheetHeader>
        <div className="flex flex-col gap-5 px-4 pb-6 text-sm">
          {isPending ? (
            <Loading />
          ) : isError ? (
            <p className="text-muted-foreground">{t("strategieKarte.fehlt")}</p>
          ) : (
            <>
              <Section title={t("strategieKarte.ziel")}>
                <p>{data.ziel}</p>
              </Section>
              <Section title={t("strategieKarte.schritte")}>
                <ol className="flex list-decimal flex-col gap-1.5 pl-5">
                  {data.schritte.map((s) => (
                    <li key={s}>{s}</li>
                  ))}
                </ol>
              </Section>
              {data.typische_fehler.length > 0 && (
                <Section title={t("strategieKarte.typischeFehler")}>
                  <ul className="flex list-disc flex-col gap-1.5 pl-5">
                    {data.typische_fehler.map((s) => (
                      <li key={s}>{s}</li>
                    ))}
                  </ul>
                </Section>
              )}
              {data.zeitmanagement && (
                <Section title={t("strategieKarte.zeitmanagement")}>
                  <p>{data.zeitmanagement}</p>
                </Section>
              )}
              {data.redemittel.length > 0 && (
                <Section title={t("strategieKarte.redemittel")}>
                  <ul className="flex list-disc flex-col gap-1.5 pl-5">
                    {data.redemittel.map((s) => (
                      <li key={s}>{s}</li>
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
    <section className="flex flex-col gap-1.5">
      <h3 className="font-semibold">{title}</h3>
      {children}
    </section>
  );
}
