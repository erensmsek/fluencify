"use client";

import { useTranslations } from "next-intl";
import { useId, useState } from "react";

import { type ExamFormat, type User } from "@/lib/api";
import { useUpdateProfile } from "@/lib/auth";
import { cn } from "@/lib/utils";

const VERSIONS: ExamFormat[] = ["digital", "papier"];

/**
 * P16-T02: Profilde "digital / papierbasiert" seçimi.
 * Seçim anında kaydedilir; katalog ve panel `user.exam_format`'a göre filtrelenir.
 */
export function PapierVersionSelect({ user }: { user: User }) {
  const t = useTranslations("papier.version");
  const id = useId();
  const update = useUpdateProfile();
  const [saved, setSaved] = useState(false);
  const current = update.isPending ? update.variables?.exam_format : user.exam_format;

  function choose(v: ExamFormat) {
    if (v === user.exam_format) return;
    setSaved(false);
    update.mutate({ exam_format: v }, { onSuccess: () => setSaved(true) });
  }

  return (
    <section aria-labelledby={`${id}-titel`} className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-7">
      <div className="flex flex-col gap-1">
        <h2 id={`${id}-titel`} className="text-h3">
          {t("titel")}
        </h2>
        <p className="text-sm text-muted-foreground">{t("text")}</p>
      </div>
      <div role="radiogroup" aria-labelledby={`${id}-titel`} className="grid gap-3 sm:grid-cols-2">
        {VERSIONS.map((v) => {
          const checked = current === v;
          return (
            <label
              key={v}
              className={cn(
                "flex cursor-pointer gap-3 rounded-[10px] border p-4 transition-colors has-[:focus-visible]:ring-3 has-[:focus-visible]:ring-tinte-200",
                checked ? "border-primary bg-subtle" : "hover:bg-subtle",
              )}
            >
              <input
                type="radio"
                name={`${id}-version`}
                value={v}
                checked={checked}
                disabled={update.isPending}
                onChange={() => choose(v)}
                className="mt-1 size-4 accent-primary"
              />
              <span className="flex flex-col gap-1">
                <span className="font-medium">{t(v)}</span>
                <span className="text-sm text-muted-foreground">{t(`${v}Text`)}</span>
              </span>
            </label>
          );
        })}
      </div>
      <p role="status" aria-live="polite" className="text-sm">
        {saved && !update.isPending && <span className="text-success">{t("gespeichert")}</span>}
        {update.isError && <span className="text-error">{t("fehler")}</span>}
      </p>
    </section>
  );
}
