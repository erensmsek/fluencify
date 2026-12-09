"use client";

import { cn } from "@/lib/utils";
import { Clock } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { LEVELS, SKILLS, useTasks, type TaskSummary } from "@/lib/tasks";

const selectClass =
  "h-8 rounded-lg border bg-background px-2 text-sm outline-none focus-visible:ring-3 focus-visible:ring-ring/50";

/** Görev kataloğu (P02-T06). Filtreler URL'de durur: ?fertigkeit=lesen&typ=LES-1&niveau=B2 */
export function CatalogView() {
  const t = useTranslations("ueben");
  const tf = useTranslations("fertigkeiten");
  const tn = useTranslations("nav");
  const params = useSearchParams();
  const router = useRouter();
  const pathname = usePathname();

  const skillParam = params.get("fertigkeit");
  const skill = SKILLS.find((s) => s === skillParam) ?? "lesen";
  const taskType = params.get("typ") ?? "";
  const level = params.get("niveau") ?? "";

  // Seçenekler (görev tipleri) yalnızca beceriye göre; liste ise tüm filtrelere göre gelir.
  const all = useTasks({ skill });
  const filtered = useTasks({ skill, task_type: taskType, level });

  function update(next: Record<string, string>) {
    const qs = new URLSearchParams(params.toString());
    for (const [k, v] of Object.entries(next)) {
      if (v) qs.set(k, v);
      else qs.delete(k);
    }
    router.replace(`${pathname}?${qs.toString()}`, { scroll: false });
  }

  const typeOptions = [
    ...new Map((all.data?.items ?? []).map((x) => [x.task_type, x.task_type_name ?? x.task_type])),
  ].sort(([a], [b]) => a.localeCompare(b));

  return (
    <div className="flex flex-col gap-6">
      <div className="flex flex-col gap-1">
        <h1 className="text-2xl font-semibold tracking-tight">{tn("ueben")}</h1>
        <p className="text-muted-foreground">{t("untertitel")}</p>
      </div>

      <div role="tablist" aria-label={t("fertigkeit")} className="flex gap-1 overflow-x-auto border-b">
        {SKILLS.map((s) => (
          <button
            key={s}
            role="tab"
            type="button"
            aria-selected={s === skill}
            onClick={() => update({ fertigkeit: s, typ: "", niveau: level })}
            className={cn(
              "-mb-px border-b-2 px-3 py-2 text-sm font-medium whitespace-nowrap outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
              s === skill
                ? "border-primary text-foreground"
                : "border-transparent text-muted-foreground hover:text-foreground",
            )}
          >
            {tf(s)}
          </button>
        ))}
      </div>

      <div className="flex flex-wrap items-end gap-3">
        <label className="flex flex-col gap-1 text-sm">
          <span className="text-muted-foreground">{t("filter.aufgabentyp")}</span>
          <select
            className={cn(selectClass, "max-w-72")}
            value={taskType}
            onChange={(e) => update({ typ: e.target.value })}
          >
            <option value="">{t("filter.alle")}</option>
            {typeOptions.map(([code, name]) => (
              <option key={code} value={code}>
                {name === code ? code : `${code} · ${name}`}
              </option>
            ))}
          </select>
        </label>
        <label className="flex flex-col gap-1 text-sm">
          <span className="text-muted-foreground">{t("filter.niveau")}</span>
          <select className={selectClass} value={level} onChange={(e) => update({ niveau: e.target.value })}>
            <option value="">{t("filter.alle")}</option>
            {LEVELS.map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </select>
        </label>
        {(taskType || level) && (
          <Button variant="ghost" onClick={() => update({ typ: "", niveau: "" })}>
            {t("filter.zuruecksetzen")}
          </Button>
        )}
        {filtered.data && (
          <p className="ml-auto text-sm text-muted-foreground">{t("anzahl", { n: filtered.data.total })}</p>
        )}
      </div>

      {filtered.isPending ? (
        <Loading />
      ) : filtered.isError ? (
        <p className="text-destructive">{t("fehler")}</p>
      ) : filtered.data.items.length === 0 ? (
        <div className="flex flex-col items-start gap-2 rounded-xl border border-dashed p-6">
          <p className="font-medium">{t("leer.titel")}</p>
          <p className="text-sm text-muted-foreground">{t("leer.text")}</p>
          {(taskType || level) && (
            <Button variant="outline" onClick={() => update({ typ: "", niveau: "" })}>
              {t("leer.aktion")}
            </Button>
          )}
        </div>
      ) : (
        <ul className="grid gap-3 sm:grid-cols-2">
          {filtered.data.items.map((task) => (
            <li key={task.id}>
              <TaskCard task={task} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function TaskCard({ task }: { task: TaskSummary }) {
  const t = useTranslations("ueben.karte");
  const last = task.last_attempt;
  return (
    <Link
      href={`/aufgabe/${task.id}`}
      className="flex h-full flex-col gap-3 rounded-xl border bg-card p-4 text-card-foreground transition-colors outline-none hover:bg-muted/50 focus-visible:ring-3 focus-visible:ring-ring/50"
    >
      <div className="flex flex-wrap items-center gap-1.5">
        <Badge variant="secondary">{task.task_type}</Badge>
        <Badge variant="outline">{task.level}</Badge>
        {task.exam_format && <Badge variant="outline">{t(task.exam_format)}</Badge>}
        {task.is_example && <Badge variant="outline">{t("beispiel")}</Badge>}
      </div>
      <div className="flex flex-col gap-0.5">
        <span className="font-medium">{task.title}</span>
        {task.task_type_name && <span className="text-sm text-muted-foreground">{task.task_type_name}</span>}
      </div>
      <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted-foreground">
        {task.work_seconds != null && (
          <span className="inline-flex items-center gap-1">
            <Clock className="size-3.5" />
            {t("minuten", { n: Math.round(task.work_seconds / 60) })}
          </span>
        )}
        {task.max_score > 0 && <span>{t("punkte", { n: task.max_score })}</span>}
        <span className={cn("ml-auto", last && "font-medium text-foreground")}>
          {last ? t("zuletzt", { raw: last.raw_score ?? 0, max: last.max_score }) : t("neu")}
        </span>
      </div>
    </Link>
  );
}
