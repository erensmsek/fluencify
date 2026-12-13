"use client";

import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { PapierVersionSelect } from "@/components/exam/papier-version-select";
import { PageTitle } from "@/components/layout/page-title";
import { Button } from "@/components/ui/button";
import { useCurrentUser, useLogout } from "@/lib/auth";

import { GoalsForm } from "./goals-form";

/** Baş harfler: "Ayşe Yılmaz" → "AY", "Eren" → "E". */
function initials(name: string) {
  return name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((p) => p.charAt(0).toLocaleUpperCase("de"))
    .join("");
}

/** Profil (Figma 31:111). */
export function ProfileView() {
  const t = useTranslations();
  const { data: user } = useCurrentUser();
  const logout = useLogout();
  if (!user) return <Loading />;

  return (
    <div className="flex flex-col gap-6">
      <PageTitle title={t("profil.titel")} />
      <section className="flex flex-col gap-5 rounded-2xl border bg-surface p-5 md:p-7">
        <div className="flex items-center gap-4">
          <span
            aria-hidden
            className="inline-flex size-14 shrink-0 items-center justify-center rounded-full bg-primary font-heading text-2xl font-bold text-primary-foreground"
          >
            {initials(user.display_name)}
          </span>
          <h2 className="min-w-0 font-heading text-2xl font-semibold tracking-[-0.4px] break-words">{user.display_name}</h2>
        </div>
        <dl className="flex flex-col border-t text-sm">
          <div className="flex flex-col gap-1 border-b py-3.5 sm:flex-row sm:gap-4">
            <dt className="shrink-0 text-muted-foreground sm:w-[180px]">{t("auth.email")}</dt>
            <dd className="font-medium break-all">{user.email}</dd>
          </div>
          <div className="flex flex-col gap-1 border-b py-3.5 sm:flex-row sm:gap-4">
            <dt className="shrink-0 text-muted-foreground sm:w-[180px]">{t("profil.rolle")}</dt>
            <dd className="font-medium">{t(`profil.rollen.${user.role}`)}</dd>
          </div>
        </dl>
      </section>
      <PapierVersionSelect user={user} />
      {/* key: kayıttan sonra sunucudaki değerlerle formu yeniden başlatır */}
      <GoalsForm key={user.id} user={user} />
      <div>
        <Button variant="outline" onClick={() => logout.mutate()}>
          {t("nav.abmelden")}
        </Button>
      </div>
    </div>
  );
}
