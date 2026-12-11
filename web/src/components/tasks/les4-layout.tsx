"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";

import { asRecord, mark } from "@/components/items/types";
import { markPassages, type MarkedSegment } from "@/lib/lesen-layout";
import { cn } from "@/lib/utils";
import type { MatchItem } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";
import { ReadingCard, SplitLayout, type Pane } from "./layout-parts";
import { MatchPanel, TargetNumber } from "./match-panel";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-4 Sprachhandlungen zuordnen: metindeki numaralı işaretli bölümler (match hedefleri,
 * hedef metni metinde aynen geçer) ↔ 8 Sprachhandlung seçeneği (A–H). İşaretli bölüme
 * tıklayınca sağdaki ilgili seçim kutusuna gidilir.
 */
function Les4Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const t = useTranslations("lesen");
  const item = task.items[0] as MatchItem;
  const value = asRecord(answers[item.id]);
  const result = results.get(item.id);
  const solution = asRecord(result?.solution);
  const [pane, setPane] = useState<Pane>("text");
  const selects = useRef(new Map<string, HTMLSelectElement>());
  const num = new Map(item.targets.map((x, i) => [x.id, i + 1]));
  const textStimulus = task.stimulus.find((s) => s.kind === "text" && s.body);

  function state(targetId: string) {
    if (!result)
      return value[targetId]
        ? "border-primary bg-primary-subtle"
        : "border-tinte-200 bg-subtle";
    return value[targetId] === solution[targetId] ? mark.correct : mark.wrong;
  }

  function goTo(targetId: string) {
    setPane("fragen");
    // Sekme değişince seçim kutusu görünür olur; odak bir sonraki karede.
    requestAnimationFrame(() => {
      const el = selects.current.get(targetId);
      el?.scrollIntoView({ block: "center", behavior: "smooth" });
      el?.focus({ preventScroll: true });
    });
  }

  function renderSegment(seg: MarkedSegment, i: number) {
    if (!seg.targetId) return <span key={i}>{seg.text}</span>;
    const id = seg.targetId;
    // <button> metin içinde satır kıramaz (hep inline-block); bu yüzden klavyeyle de çalışan span.
    return (
      <span
        key={i}
        role="button"
        tabIndex={0}
        title={t("abschnittWaehlen", { n: num.get(id)! })}
        onClick={() => goTo(id)}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            goTo(id);
          }
        }}
        className={cn(
          "cursor-pointer rounded-[4px] border-b-[3px] px-0.5 outline-none [box-decoration-break:clone] focus-visible:ring-3 focus-visible:ring-tinte-200",
          state(id),
        )}
      >
        <sup className="mr-1 rounded-[4px] bg-primary px-1 font-sans text-[11px] font-semibold text-primary-foreground not-italic">
          <span className="sr-only">{t("abschnitt")} </span>
          {num.get(id)}
        </sup>
        {seg.text}
      </span>
    );
  }

  return (
    <SplitLayout
      pane={pane}
      onPaneChange={setPane}
      text={task.stimulus.map((s) =>
        s === textStimulus ? (
          <ReadingCard key={s.id} title={s.title}>
            <div className="font-reading text-base leading-8 whitespace-pre-line">
              {markPassages(s.body!, item.targets).map(renderSegment)}
            </div>
          </ReadingCard>
        ) : (
          renderStimulus(s)
        ),
      )}
      panel={
        <>
          <MatchPanel
            item={item}
            value={value}
            onChange={(v) => setAnswer(item.id, v)}
            disabled={disabled}
            result={result}
            optionsTitle={t("sprachhandlungen")}
            selectLabel={(n) => t("sprachhandlungFuer", { n })}
            selectRef={(id, el) => {
              if (el) selects.current.set(id, el);
              else selects.current.delete(id);
            }}
            renderTarget={(target, i) => (
              <p className="flex gap-2 text-sm">
                <TargetNumber n={i + 1} />
                <span className="line-clamp-2 font-reading text-muted-foreground italic">
                  „{target.text}“
                </span>
              </p>
            )}
          />
          {result && (
            <ItemFeedback
              result={result}
              className="rounded-2xl border bg-surface px-4 pb-4"
            />
          )}
          {footer}
        </>
      }
    />
  );
}

export const les4Layout: TaskLayout = {
  component: Les4Layout,
  accepts: (task) =>
    task.items.length === 1 &&
    task.items[0].type === "match" &&
    task.stimulus.some((s) => s.kind === "text" && s.body),
};
