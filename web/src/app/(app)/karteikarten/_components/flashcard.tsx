"use client";

import { RotateCcw } from "lucide-react";
import { useTranslations } from "next-intl";

import { cn } from "@/lib/utils";

import type { FlashCard } from "../_lib/api";
import { genderKey, headword } from "../_lib/session-core";

/** Artikel renkleri (yaygın öğretim kuralı): der mavi, die kırmızı, das yeşil. Renk tek başına anlam taşımaz, artikel yazılı. */
const GENDER_CLASS = {
  der: "text-sky-700",
  die: "text-rose-700",
  das: "text-emerald-700",
} as const;

/**
 * Çevrilebilir kart (P11-T02/T03). Ön yüz: kelime (isimlerde artikeliyle). Arka yüz: basit
 * Almanca tanım, çoğul, örnek cümle, Türkçesi. Tıklama veya Leertaste ile çevrilir.
 */
export function Flashcard({
  card,
  flipped,
  onFlip,
}: {
  card: FlashCard;
  flipped: boolean;
  onFlip: () => void;
}) {
  const t = useTranslations("karteikarten");
  const gender = genderKey(card.article);
  return (
    <button
      type="button"
      onClick={onFlip}
      aria-pressed={flipped}
      aria-label={flipped ? t("karte.zurueckdrehen") : t("karte.umdrehen")}
      className="group relative block h-[340px] w-full rounded-[20px] text-left outline-none [perspective:1200px] focus-visible:ring-3 focus-visible:ring-ring/50 md:h-[360px]"
    >
      <span
        className={cn(
          "relative block size-full transition-transform duration-500 [transform-style:preserve-3d] motion-reduce:transition-none",
          flipped && "[transform:rotateY(180deg)]",
        )}
      >
        {/* Ön yüz */}
        <span
          aria-hidden={flipped}
          className="absolute inset-0 flex flex-col items-center justify-center gap-3 rounded-[20px] border bg-surface px-6 shadow-sm [backface-visibility:hidden]"
        >
          <span className="text-xs font-semibold tracking-[0.1em] text-muted-foreground uppercase">{card.pos}</span>
          <span className="text-center font-heading text-4xl font-bold tracking-[-1px] md:text-5xl">
            {gender ? (
              <>
                <span className={GENDER_CLASS[gender]}>{card.article}</span> {card.word}
              </>
            ) : (
              card.word
            )}
          </span>
          <span className="mt-4 flex items-center gap-1.5 text-sm text-muted-foreground">
            <RotateCcw aria-hidden className="size-4" />
            {t("karte.hinweisVorne")}
          </span>
        </span>

        {/* Arka yüz */}
        <span
          aria-hidden={!flipped}
          className="absolute inset-0 flex flex-col justify-center gap-4 overflow-y-auto rounded-[20px] border border-primary/30 bg-primary-subtle px-6 py-6 [backface-visibility:hidden] [transform:rotateY(180deg)] md:px-10"
        >
          <span className="font-heading text-2xl font-bold tracking-[-0.5px]">{headword(card)}</span>
          <span className="text-lg leading-7">{card.definition}</span>
          {card.plural && (
            <span className="text-sm">
              <span className="font-semibold">{t("plural")}:</span> {card.plural}
            </span>
          )}
          {card.example && (
            <span className="text-sm italic">
              <span className="font-semibold not-italic">{t("beispiel")}:</span> {card.example}
            </span>
          )}
          {card.translation_tr && (
            <span lang="tr" className="text-sm text-muted-foreground">
              <span className="font-semibold">{t("tuerkisch")}:</span> {card.translation_tr}
            </span>
          )}
        </span>
      </span>
    </button>
  );
}

/** İnce ilerleme çubuğu. */
export function ProgressBar({ value, label }: { value: number; label: string }) {
  return (
    <div
      role="progressbar"
      aria-label={label}
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(value * 100)}
      className="h-2 w-full overflow-hidden rounded-full bg-subtle"
    >
      <div className="h-full rounded-full bg-primary transition-[width]" style={{ width: `${value * 100}%` }} />
    </div>
  );
}
