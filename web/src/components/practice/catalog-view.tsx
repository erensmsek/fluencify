"use client";

import { ChevronDown, Timer } from "lucide-react";
import Link from "next/link";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { PapierVersionHint } from "@/components/exam/papier-version-hint";
import { LevelBadge } from "@/components/ui/level-badge";
import { ScoreBar, SKILL_STYLE, TaskTypeBadge } from "@/components/ui/skill";
import { useCurrentUser } from "@/lib/auth";
import { cn } from "@/lib/utils";
import { LEVELS, SKILLS, useTasks, type TaskSummary } from "@/lib/tasks";

/** Figma 25:198 · Select: 38 px, köşe 10, border/strong, sağda ok. */
function Select({ className, ...props }: React.ComponentProps<"select">) {
  return (
    <span className={cn("relative inline-flex", className)}>
      <select
        {...props}
        className="h-[38px] w-full appearance-none rounded-[10px] border border-border-strong bg-surface pr-9 pl-3 text-sm outline-none focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200"
      />
      <ChevronDown aria-hidden className="pointer-events-none absolute top-1/2 right-2.5 size-4 -translate-y-1/2 text-muted-foreground" />
    </span>
  );
}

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

  // P16-T02: katalog profildeki TestDaF sürümüne göre süzülür (GEN-* her iki sürümde).
  const examFormat = useCurrentUser().data?.exam_format;
  // Seçenekler (görev tipleri) yalnızca beceriye göre; liste ise tüm filtrelere göre gelir.
  const all = useTasks({ skill, exam_format: examFormat });
  const filtered = useTasks({ skill, task_type: taskType, level, exam_format: examFormat });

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
      <PageTitle title={tn("ueben")} subtitle={t("untertitel")} />
      <PapierVersionHint />

      <div role="tablist" aria-label={t("fertigkeit")} className="flex gap-1 overflow-x-auto overflow-y-hidden border-b [scrollbar-width:none] [&::-webkit-scrollbar]:hidden max-sm:[mask-image:linear-gradient(to_right,black_85%,transparent)]">
        {SKILLS.map((s) => {
          const Icon = SKILL_STYLE[s].icon;
          const active = s === skill;
          return (
          <button
            key={s}
            role="tab"
            type="button"
            aria-selected={active}
            onClick={() => update({ fertigkeit: s, typ: "", niveau: level })}
            className={cn(
              "-mb-px inline-flex items-center gap-2 rounded-t-sm border-b-[2.5px] px-3.5 py-3 text-sm whitespace-nowrap outline-none focus-visible:ring-3 focus-visible:ring-ring/50",
              active
                ? cn("font-semibold text-foreground", SKILL_STYLE[s].border)
                : "border-transparent font-medium text-muted-foreground hover:text-foreground",
            )}
          >
            {Icon && <Icon aria-hidden className={cn("size-4", active && SKILL_STYLE[s].text)} />}
            {tf(s)}
          </button>
          );
        })}
      </div>

      <div className="flex flex-wrap items-end gap-3">
        <label className="flex flex-col gap-1.5">
          <span className="text-[13px] text-muted-foreground">{t("filter.aufgabentyp")}</span>
          <Select
            className="w-[min(288px,80vw)]"
            value={taskType}
            onChange={(e) => update({ typ: e.target.value })}
          >
            <option value="">{t("filter.alle")}</option>
            {typeOptions.map(([code, name]) => (
              <option key={code} value={code}>
                {name === code ? code : `${code} · ${name}`}
              </option>
            ))}
          </Select>
        </label>
        <label className="flex flex-col gap-1.5">
          <span className="text-[13px] text-muted-foreground">{t("filter.niveau")}</span>
          <Select className="w-[120px]" value={level} onChange={(e) => update({ niveau: e.target.value })}>
            <option value="">{t("filter.alle")}</option>
            {LEVELS.map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </Select>
        </label>
        {(taskType || level) && (
          <Button variant="tertiary" onClick={() => update({ typ: "", niveau: "" })}>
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
        <div className="flex flex-col items-start gap-2 rounded-2xl border border-dashed border-border-strong bg-surface p-6">
          <p className="font-medium">{t("leer.titel")}</p>
          <p className="text-sm text-muted-foreground">{t("leer.text")}</p>
          {(taskType || level) && (
            <Button variant="outline" onClick={() => update({ typ: "", niveau: "" })}>
              {t("leer.aktion")}
            </Button>
          )}
        </div>
      ) : (
        <ul className="grid gap-4 md:grid-cols-2">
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

/** Görev kartı (Figma 25:213 · Aufgabenkarte; hover: Tinte 300 çerçeve + yumuşak gölge). */
function TaskCard({ task }: { task: TaskSummary }) {
  const t = useTranslations("ueben.karte");
  const last = task.last_attempt;
  const ratio = last && last.max_score > 0 ? Math.min(1, (last.raw_score ?? 0) / last.max_score) : 0;
  return (
    <Link
      href={`/aufgabe/${task.id}`}
      className="flex h-full flex-col gap-3.5 rounded-2xl border bg-surface px-5 pt-5 pb-[18px] text-card-foreground transition-[border-color,box-shadow] outline-none hover:border-tinte-300 hover:shadow-[0_6px_18px_0_rgb(46_64_209/0.1)] focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200"
    >
      <div className="flex flex-wrap items-center gap-1.5">
        <TaskTypeBadge skill={task.skill} code={task.task_type} />
        <LevelBadge level={task.level} />
        {task.exam_format && (
          <span className="rounded-md border px-2 py-0.5 text-xs leading-[18px] font-medium text-muted-foreground">
            {t(task.exam_format)}
          </span>
        )}
        {task.is_example && (
          <span className="rounded-md bg-marker-subtle px-2 py-0.5 text-xs leading-[18px] font-medium text-foreground">
            {t("beispiel")}
          </span>
        )}
      </div>
      <div className="flex flex-col gap-[3px]">
        <span className="font-heading text-[19px] leading-snug font-semibold tracking-[-0.3px]">{task.title}</span>
        {task.task_type_name && <span className="text-sm text-muted-foreground">{task.task_type_name}</span>}
      </div>
      <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-muted-foreground">
        {task.work_seconds != null && (
          <span className="inline-flex items-center gap-[5px]">
            <Timer aria-hidden className="size-3.5" />
            {t("minuten", { n: Math.round(task.work_seconds / 60) })}
          </span>
        )}
        {task.max_score > 0 && <span>{t("punkte", { n: task.max_score })}</span>}
        {last ? (
          <span className="ml-auto inline-flex items-center gap-2 font-semibold text-foreground">
            <ScoreBar skill={task.skill} ratio={ratio} className="w-14" />
            {t("zuletzt", { raw: last.raw_score ?? 0, max: last.max_score })}
          </span>
        ) : (
          <span className="ml-auto">{t("neu")}</span>
        )}
      </div>
    </Link>
  );
}
