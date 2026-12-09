"use client";

import { cn } from "@/lib/utils";
import { useTranslations } from "next-intl";

import type { MatchItem } from "@/lib/tasks";

import { asRecord, mark, type ItemProps } from "./types";

const letter = (i: number) => String.fromCharCode(65 + i);

/** Eşleştirme: her hedef için bir seçenek. Kullanılan seçenekler soluklaşır. */
export function Match({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<MatchItem, Record<string, string>>) {
  const t = useTranslations("items");
  const answers = value ?? {};
  const solution = asRecord(result?.solution);
  const used = new Set(Object.values(answers).filter(Boolean));
  const label = new Map(item.options.map((o, i) => [o.id, letter(i)]));

  return (
    <div className="flex flex-col gap-4">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <div className="rounded-lg bg-muted/60 p-3">
        <p className="mb-2 text-sm font-medium text-muted-foreground">{t("optionen")}</p>
        <ul className="flex flex-col gap-1.5 text-sm">
          {item.options.map((o, i) => (
            <li key={o.id} className={cn("flex gap-2", used.has(o.id) && "opacity-45")}>
              <span className="w-4 shrink-0 font-semibold">{letter(i)}</span>
              <span>
                {o.text}
                {used.has(o.id) && <span className="sr-only"> ({t("vergeben")})</span>}
              </span>
            </li>
          ))}
        </ul>
      </div>
      <ol className="flex flex-col gap-2">
        {item.targets.map((target, i) => {
          const chosen = answers[target.id] ?? "";
          const right = solution[target.id];
          const state = result ? (chosen === right ? mark.correct : mark.wrong) : "";
          return (
            <li
              key={target.id}
              className={cn(
                "flex flex-col gap-2 rounded-lg border p-3 sm:flex-row sm:items-center",
                state,
              )}
            >
              <span className="flex-1">
                <span className="mr-2 font-semibold">{i + 1}.</span>
                {target.text}
              </span>
              <span className="flex items-center gap-2">
                <select
                  aria-label={t("zuordnung", { n: i + 1 })}
                  value={chosen}
                  disabled={disabled}
                  onChange={(e) => onChange({ ...answers, [target.id]: e.target.value })}
                  className="w-full rounded-md border bg-background px-2 py-1 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50 sm:w-24"
                >
                  <option value="">–</option>
                  {item.options.map((o, j) => (
                    <option key={o.id} value={o.id}>
                      {letter(j)}
                      {used.has(o.id) && o.id !== chosen ? ` (${t("vergeben")})` : ""}
                    </option>
                  ))}
                </select>
                {result && chosen !== right && right && (
                  <span className="text-sm font-medium whitespace-nowrap text-emerald-700 dark:text-emerald-400">
                    → {label.get(right)}
                  </span>
                )}
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
