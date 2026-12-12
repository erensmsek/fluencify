"use client";

import { ChevronDown } from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { NativeSelect } from "@/components/ui/native-select";
import { ApiError, type User } from "@/lib/api";
import { useUpdateProfile } from "@/lib/auth";
import { localIsoDate } from "@/lib/goal-core";
import { MAIN_SKILLS, type MainSkill } from "@/lib/progress-core";
import { cn } from "@/lib/utils";

const TDN_GOALS = [3, 4, 5] as const;
const LEVELS = ["A1", "A2", "B1", "B2", "C1"] as const;

type FormState = {
  name: string;
  target: string;
  bySkill: Record<MainSkill, string>;
  examDate: string;
  level: string;
};

function fromUser(user: User): FormState {
  const bySkill = Object.fromEntries(
    MAIN_SKILLS.map((s) => [s, user.target_tdn_by_skill?.[s] ? String(user.target_tdn_by_skill[s]) : ""]),
  ) as Record<MainSkill, string>;
  return {
    name: user.display_name,
    target: user.target_tdn ? String(user.target_tdn) : "",
    bySkill,
    examDate: user.exam_date ?? "",
    level: user.self_level ?? "",
  };
}

/** Profil › Ziele und Prüfung (P06-T07). */
export function GoalsForm({ user }: { user: User }) {
  const t = useTranslations("profil.ziele");
  const tf = useTranslations("fertigkeiten");
  const tt = useTranslations("tdn");
  const id = useId();
  const update = useUpdateProfile();
  const [form, setForm] = useState<FormState>(() => fromUser(user));
  const [saved, setSaved] = useState(false);
  const hasSkillGoals = MAIN_SKILLS.some((s) => form.bySkill[s]);
  const [showSkills, setShowSkills] = useState(hasSkillGoals);

  const change = (patch: Partial<FormState>) => {
    setSaved(false);
    setForm((f) => ({ ...f, ...patch }));
  };

  const onSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const bySkill = Object.fromEntries(
      MAIN_SKILLS.filter((s) => form.bySkill[s]).map((s) => [s, Number(form.bySkill[s])]),
    );
    update.mutate(
      {
        display_name: form.name,
        target_tdn: form.target ? Number(form.target) : null,
        target_tdn_by_skill: Object.keys(bySkill).length ? bySkill : null,
        exam_date: form.examDate || null,
        self_level: form.level || null,
      },
      { onSuccess: (u) => (setForm(fromUser(u)), setSaved(true)) },
    );
  };

  const errorText =
    update.error instanceof ApiError && update.error.status === 422 && update.error.message
      ? `${t("fehler")} ${update.error.message}`
      : t("fehler");

  return (
    <section aria-labelledby={`${id}-titel`} className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-7">
      <div className="flex flex-col gap-1">
        <h2 id={`${id}-titel`} className="text-h3">
          {t("titel")}
        </h2>
        <p className="text-sm text-muted-foreground">{t("text")}</p>
      </div>
      <form onSubmit={onSubmit} className="flex flex-col gap-5" noValidate>
        <Field id={`${id}-name`} label={t("name")}>
          <Input
            id={`${id}-name`}
            value={form.name}
            maxLength={100}
            required
            autoComplete="name"
            aria-invalid={!form.name.trim() || undefined}
            onChange={(e) => change({ name: e.target.value })}
          />
        </Field>

        <div className="grid gap-5 sm:grid-cols-2">
          <Field id={`${id}-ziel`} label={t("zielTdn")}>
            <NativeSelect id={`${id}-ziel`} value={form.target} onChange={(e) => change({ target: e.target.value })}>
              <option value="">{t("keinZiel")}</option>
              {TDN_GOALS.map((g) => (
                <option key={g} value={g}>
                  {tt(String(g) as "3" | "4" | "5")}
                </option>
              ))}
            </NativeSelect>
          </Field>
          <Field id={`${id}-termin`} label={t("pruefungstermin")} hint={t("terminHinweis")}>
            <Input
              id={`${id}-termin`}
              type="date"
              min={localIsoDate()}
              aria-describedby={`${id}-termin-hinweis`}
              value={form.examDate}
              onChange={(e) => change({ examDate: e.target.value })}
            />
          </Field>
        </div>

        <div className="flex flex-col gap-3 rounded-[10px] bg-subtle p-4">
          <button
            type="button"
            aria-expanded={showSkills}
            aria-controls={`${id}-teilziele`}
            onClick={() => setShowSkills((v) => !v)}
            className="flex w-fit items-center gap-1.5 rounded-lg text-sm font-medium outline-none focus-visible:ring-3 focus-visible:ring-tinte-200"
          >
            {t("teilziele")}
            <ChevronDown aria-hidden className={cn("size-4 transition-transform", showSkills && "rotate-180")} />
          </button>
          {showSkills && (
            <div id={`${id}-teilziele`} className="flex flex-col gap-3">
              <p className="text-sm text-muted-foreground">{t("teilzieleHinweis")}</p>
              <div className="grid gap-4 sm:grid-cols-2">
                {MAIN_SKILLS.map((s) => (
                  <Field key={s} id={`${id}-${s}`} label={tf(s)}>
                    <NativeSelect
                      id={`${id}-${s}`}
                      value={form.bySkill[s]}
                      onChange={(e) => change({ bySkill: { ...form.bySkill, [s]: e.target.value } })}
                    >
                      <option value="">{t("wieGesamt")}</option>
                      {TDN_GOALS.map((g) => (
                        <option key={g} value={g}>
                          {tt(String(g) as "3" | "4" | "5")}
                        </option>
                      ))}
                    </NativeSelect>
                  </Field>
                ))}
              </div>
            </div>
          )}
        </div>

        <Field id={`${id}-niveau`} label={t("selbst")} hint={t("selbstHinweis")}>
          <NativeSelect
            id={`${id}-niveau`}
            value={form.level}
            className="sm:max-w-[calc(50%-10px)]"
            aria-describedby={`${id}-niveau-hinweis`}
            onChange={(e) => change({ level: e.target.value })}
          >
            <option value="">{t("keineAngabe")}</option>
            {LEVELS.map((l) => (
              <option key={l} value={l}>
                {l}
              </option>
            ))}
          </NativeSelect>
        </Field>

        <div className="flex flex-wrap items-center gap-4">
          <Button type="submit" disabled={update.isPending || !form.name.trim()}>
            {update.isPending ? t("speichertGerade") : t("speichern")}
          </Button>
          <p role="status" aria-live="polite" className="text-sm">
            {saved && <span className="text-success">{t("gespeichert")}</span>}
            {update.isError && <span className="text-error">{errorText}</span>}
          </p>
        </div>
      </form>
    </section>
  );
}

function Field({ id, label, hint, children }: { id: string; label: string; hint?: string; children: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-2">
      <label htmlFor={id} className="text-sm font-medium">
        {label}
      </label>
      {children}
      {hint && (
        <p id={`${id}-hinweis`} className="text-xs text-muted-foreground">
          {hint}
        </p>
      )}
    </div>
  );
}
