"use client";

import { Lock } from "lucide-react";
import { useTranslations } from "next-intl";

import { ItemCard, ReadingCard } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-2 Textabschnitte ordnen: tek sütun. Metnin başı (görevdeki metin uyaranı) sabit ve
 * sürüklenemez gösterilir; puanlamaya dahil değildir. Altında sıralanacak 5 parça
 * (karar 2026-12-11, P03 devir notları).
 */
function Les2Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  footer,
}: LayoutProps) {
  const t = useTranslations("lesen");
  const item = task.items[0];
  const anfang = task.stimulus.filter((s) => s.kind === "text" && s.body);
  return (
    <div className="mx-auto flex w-full max-w-3xl flex-col gap-4">
      {anfang.map((s) => (
        <ReadingCard
          key={s.id}
          title={s.title}
          eyebrow={
            <>
              <Lock aria-hidden className="size-3.5" />
              {t("textanfang")}
            </>
          }
          className="border-dashed bg-subtle"
        >
          <div className="font-reading text-base leading-7 whitespace-pre-line">
            {s.body}
          </div>
        </ReadingCard>
      ))}
      <ItemCard
        item={item}
        index={0}
        showIndex={false}
        value={answers[item.id]}
        onChange={(v) => setAnswer(item.id, v)}
        disabled={disabled}
        result={results.get(item.id)}
      />
      {footer}
    </div>
  );
}

export const les2Layout: TaskLayout = {
  component: Les2Layout,
  accepts: (task) => task.items.length === 1 && task.items[0].type === "order",
};
