"use client";

import { Check } from "lucide-react";
import { useState } from "react";

import { asRecord, mark } from "@/components/items/types";
import { cn } from "@/lib/utils";
import type { CategoryItem } from "@/lib/tasks";

import { ItemFeedback } from "./item-feedback";
import { SplitLayout, type Pane } from "./layout-parts";
import { NumberedText } from "./les3-layout";
import { TargetNumber } from "./match-panel";
import type { LayoutProps, TaskLayout } from "./types";

/**
 * LES-5 Aussagen Kategorien zuordnen: metin solda, sağda 7 ifade kartı. Her kartta 4 kategori
 * düğmesi (radyo grubu). 4 sütunlu tablo 26 rem'lik panele ve 360 px'e sığmadığı için kart.
 */
function Les5Layout({
  task,
  answers,
  setAnswer,
  disabled,
  results,
  renderStimulus,
  footer,
}: LayoutProps) {
  const item = task.items[0] as CategoryItem;
  const value = asRecord(answers[item.id]);
  const result = results.get(item.id);
  const solution = asRecord(result?.solution);
  const [pane, setPane] = useState<Pane>("text");

  return (
    <SplitLayout
      pane={pane}
      onPaneChange={setPane}
      text={task.stimulus.map((s) =>
        s.kind === "text" && s.body ? (
          <NumberedText key={s.id} stimulus={s} />
        ) : (
          renderStimulus(s)
        ),
      )}
      panel={
        <>
          {item.prompt && (
            <p className="text-[15px] font-medium">{item.prompt}</p>
          )}
          <ol className="flex flex-col gap-2">
            {item.statements.map((st, i) => {
              const chosen = value[st.id];
              return (
                <li
                  key={st.id}
                  className={cn(
                    "flex flex-col gap-2.5 rounded-[10px] border bg-surface p-3",
                    result &&
                      (chosen === solution[st.id] ? mark.correct : mark.wrong),
                  )}
                >
                  <p
                    className="flex gap-2 text-sm leading-5"
                    id={`aussage-${st.id}`}
                  >
                    <TargetNumber n={i + 1} />
                    <span>{st.text}</span>
                  </p>
                  <div
                    role="radiogroup"
                    aria-labelledby={`aussage-${st.id}`}
                    className="flex flex-wrap gap-1.5"
                  >
                    {item.categories.map((c) => {
                      const on = chosen === c.id;
                      const isRight = result && solution[st.id] === c.id;
                      return (
                        <button
                          key={c.id}
                          type="button"
                          role="radio"
                          aria-checked={on}
                          disabled={disabled}
                          onClick={() =>
                            setAnswer(item.id, { ...value, [st.id]: c.id })
                          }
                          className={cn(
                            "inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-[13px] font-medium outline-none focus-visible:ring-3 focus-visible:ring-tinte-200 disabled:cursor-default",
                            !result &&
                              (on
                                ? "border-primary bg-primary text-primary-foreground"
                                : "bg-surface hover:bg-subtle"),
                            result &&
                              on &&
                              !isRight &&
                              "border-error bg-error-subtle text-foreground",
                            isRight &&
                              "border-success bg-success-subtle text-foreground",
                          )}
                        >
                          {isRight && (
                            <Check
                              aria-hidden
                              className="size-3.5 text-success"
                            />
                          )}
                          {c.text}
                        </button>
                      );
                    })}
                  </div>
                </li>
              );
            })}
          </ol>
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

export const les5Layout: TaskLayout = {
  component: Les5Layout,
  accepts: (task) =>
    task.items.length === 1 && task.items[0].type === "category",
};
