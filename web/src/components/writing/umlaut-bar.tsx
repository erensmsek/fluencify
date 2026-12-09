"use client";

import { useTranslations } from "next-intl";

import { Button } from "@/components/ui/button";
import { UMLAUTS } from "@/lib/writing-core";

/** ä ö ü Ä Ö Ü ß düğmeleri. Tıklama editörün odağını ve imleç konumunu bozmaz. */
export function UmlautBar({ onInsert, disabled }: { onInsert: (char: string) => void; disabled?: boolean }) {
  const t = useTranslations("schreiben");
  return (
    <div className="flex flex-wrap items-center gap-x-3 gap-y-2">
      <div role="group" aria-label={t("umlaute")} className="flex flex-wrap gap-1">
        {UMLAUTS.map((c) => (
          <Button
            key={c}
            type="button"
            variant="outline"
            size="sm"
            disabled={disabled}
            className="min-w-9 font-reading text-base"
            aria-label={t("einfuegen", { zeichen: c })}
            // mousedown'u engellemek, textarea'nın odağını (ve seçimini) kaybetmesini önler.
            onMouseDown={(e) => e.preventDefault()}
            onClick={() => onInsert(c)}
          >
            {c}
          </Button>
        ))}
      </div>
      <p className="text-xs text-muted-foreground">{t("kurzbefehl")}</p>
    </div>
  );
}
