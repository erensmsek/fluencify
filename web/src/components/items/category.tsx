"use client";

import { cn } from "@/lib/utils";

import type { CategoryItem } from "@/lib/tasks";

import { asRecord, mark, type ItemProps } from "./types";

/** Kategori tablosu: her ifade için bir sütun (ör. richtig / falsch / Text sagt dazu nichts). */
export function Category({
  item,
  value,
  onChange,
  disabled,
  result,
}: ItemProps<CategoryItem, Record<string, string>>) {
  const answers = value ?? {};
  const solution = asRecord(result?.solution);

  return (
    <div className="flex flex-col gap-3">
      {item.prompt && <p className="font-medium">{item.prompt}</p>}
      <div className="overflow-x-auto">
        <table className="w-full border-separate border-spacing-y-1.5 text-sm">
          <thead>
            <tr>
              <th className="sr-only">#</th>
              {item.categories.map((c) => (
                <th
                  key={c.id}
                  scope="col"
                  className="w-16 px-1 pb-1 text-center align-bottom text-xs font-medium text-muted-foreground sm:w-24"
                >
                  {c.text}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {item.statements.map((s, i) => {
              const chosen = answers[s.id];
              const state = result ? (chosen === solution[s.id] ? mark.correct : mark.wrong) : "";
              return (
                <tr key={s.id}>
                  <th
                    scope="row"
                    className={cn("rounded-l-lg border-y border-l p-2 text-left font-normal", state)}
                  >
                    <span className="mr-2 font-semibold">{i + 1}.</span>
                    {s.text}
                  </th>
                  {item.categories.map((c, j) => {
                    const isSolution = result && solution[s.id] === c.id;
                    return (
                      <td
                        key={c.id}
                        className={cn(
                          "border-y p-2 text-center",
                          j === item.categories.length - 1 && "rounded-r-lg border-r",
                          state,
                        )}
                      >
                        <input
                          type="radio"
                          name={`cat-${item.id}-${s.id}`}
                          aria-label={`${i + 1}. ${c.text}`}
                          checked={chosen === c.id}
                          disabled={disabled}
                          onChange={() => onChange({ ...answers, [s.id]: c.id })}
                          className={cn(
                            "size-4 accent-primary",
                            isSolution && "outline-2 outline-offset-2 outline-emerald-600",
                          )}
                        />
                      </td>
                    );
                  })}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
