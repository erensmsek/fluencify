"use client";

import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useCurrentUser, useLogout } from "@/lib/auth";

export function ProfileView() {
  const t = useTranslations();
  const { data: user } = useCurrentUser();
  const logout = useLogout();
  if (!user) return <Loading />;

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold tracking-tight">{t("profil.titel")}</h1>
      <Card>
        <CardHeader>
          <CardTitle>{user.display_name}</CardTitle>
        </CardHeader>
        <CardContent>
          <dl className="grid grid-cols-[auto_1fr] gap-x-4 gap-y-2 text-sm">
            <dt className="text-muted-foreground">{t("auth.email")}</dt>
            <dd className="break-all">{user.email}</dd>
            <dt className="text-muted-foreground">{t("profil.rolle")}</dt>
            <dd>{t(`profil.rollen.${user.role}`)}</dd>
          </dl>
        </CardContent>
      </Card>
      <div>
        <Button variant="outline" onClick={() => logout.mutate()}>
          {t("nav.abmelden")}
        </Button>
      </div>
    </div>
  );
}
