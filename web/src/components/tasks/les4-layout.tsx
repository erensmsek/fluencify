"use client";

import { useTranslations } from "next-intl";
import { useRef, useState } from "react";

import { asRecord, mark } from "@/components/items/types";
import { letter, markPassages, type MarkedSegment } from "@/lib/lesen-layout";
import { cn } from "@/lib/utils";
import type { MatchItem } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";
import { PaneSwitch, ReadingCard, stickyPanel, type Pane } from "./layout-parts";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-4 Sprachhandlungen zuordnen: metindeki numaralı işaretli bölümler (match hedefleri,
 * hedef metni metinde aynen geçer) ↔ 8 Sprachhandlung seçeneği (A–H). İşaretli bölüme
 * tıklayınca sağdaki ilgili seçim kutusuna gidilir.
 */
function Les4Layout({ task, answers, setAnswer, disabled, results, renderStimulus, footer }: LayoutProps) {
  const t = useTranslations("lesen");
  const ti = useTranslations("items");
  const item = task.items[0] as MatchItem;
  const value = asRecord(answers[item.id]);
  const result = results.get(item.id);
  const solution = asRecord(result?.solution);
  const [pane, setPane] = useState<Pane>("text");
  const selects = useRef(new Map<string, HTMLSelectElement>());
  const num = new Map(item.targets.map((x, i) => [x.id, i + 1]));
  const used = new Set(Object.values(value).filter(Boolean));
  const textStimulus = task.stimulus.find((s) => s.kind === "text" && s.body);

  function state(targetId: string) {
    if (!result) return value[targetId] ? "border-primary bg-primary-subtle" : "border-tinte-200 bg-subtle";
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
    <div className="flex flex-col gap-4">
      <PaneSwitch pane={pane} onChange={setPane} />
      <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)]">
        <div className={cn("flex flex-col gap-4", pane !== "text" && "max-lg:hidden")}>
          {task.stimulus.map((s) =>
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
        </div>

        <div className={cn(stickyPanel, pane !== "fragen" && "max-lg:hidden")}>
          <section aria-labelledby="les4-optionen" className="rounded-2xl border bg-surface px-4 pt-4 pb-4">
            <h2 id="les4-optionen" className="mb-2 text-[11px] font-semibold tracking-[1px] text-muted-foreground uppercase">
              {t("sprachhandlungen")}
            </h2>
            <ul className="flex flex-col gap-1 text-sm leading-5">
              {item.options.map((o, i) => (
                <li key={o.id} className={cn("flex gap-2", used.has(o.id) && !result && "opacity-45")}>
                  <span className="w-4 shrink-0 font-semibold">{letter(i)}</span>
                  <span>
                    {o.text}
                    {used.has(o.id) && <span className="sr-only"> ({ti("vergeben")})</span>}
                  </span>
                </li>
              ))}
            </ul>
          </section>

          <ol className="flex flex-col gap-2">
            {item.targets.map((target, i) => {
              const chosen = value[target.id] ?? "";
              const right = solution[target.id];
              return (
                <li key={target.id} className={cn("flex flex-col gap-2 rounded-[10px] border bg-surface p-3", result && state(target.id))}>
                  <p className="flex gap-2 text-sm">
                    <span className="h-fit rounded-[4px] bg-primary px-1.5 text-[11px] leading-[18px] font-semibold text-primary-foreground">
                      {i + 1}
                    </span>
                    <span className="line-clamp-2 font-reading text-muted-foreground italic">„{target.text}“</span>
                  </p>
                  <div className="flex items-center gap-2">
                    <select
                      ref={(el) => {
                        if (el) selects.current.set(target.id, el);
                        else selects.current.delete(target.id);
                      }}
                      aria-label={t("sprachhandlungFuer", { n: i + 1 })}
                      value={chosen}
                      disabled={disabled}
                      onChange={(e) => setAnswer(item.id, { ...value, [target.id]: e.target.value })}
                      className="w-full rounded-lg border border-border-strong bg-surface px-2 py-1.5 text-sm outline-none focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200"
                    >
                      <option value="">{ti("auswaehlen")}</option>
                      {item.options.map((o, j) => (
                        <option key={o.id} value={o.id}>
                          {letter(j)} · {o.text}
                          {used.has(o.id) && o.id !== chosen ? ` (${ti("vergeben")})` : ""}
                        </option>
                      ))}
                    </select>
                    {result && chosen !== right && right && (
                      <span className="text-sm font-semibold whitespace-nowrap text-success">
                        → {letter(item.options.findIndex((o) => o.id === right))}
                      </span>
                    )}
                  </div>
                </li>
              );
            })}
          </ol>
          {result && <ItemFeedback result={result} className="rounded-2xl border bg-surface px-4 pb-4" />}
          {footer}
        </div>
      </div>
    </div>
  );
}

export const les4Layout: TaskLayout = {
  component: Les4Layout,
  accepts: (task) =>
    task.items.length === 1 &&
    task.items[0].type === "match" &&
    task.stimulus.some((s) => s.kind === "text" && s.body),
};
