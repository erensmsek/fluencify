"use client";

import { Sparkles } from "lucide-react";
import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { useDemoAnswer } from "@/lib/demo";

/** Demo (P07-T01): hazır metni editöre koyar. Önbellek yalnızca birebir aynı metinde çalışır. */
export function DemoWritingAnswer({ taskId, onInsert }: { taskId: string; onInsert: (text: string) => void }) {
  const t = useTranslations("demo");
  const answer = useDemoAnswer(taskId);
  if (!answer?.text) return null;
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-[10px] border border-dashed px-3 py-2 text-sm">
      <span className="text-muted-foreground">{t("hinweis")}</span>
      <Button size="sm" variant="outline" onClick={() => onInsert(answer.text!)}>
        <Sparkles />
        {t("textEinfuegen")}
      </Button>
    </div>
  );
}
