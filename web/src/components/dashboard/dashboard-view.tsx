"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";

import { Loading } from "@/components/common/loading";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useCurrentUser } from "@/lib/auth";

import { RecentAttempts } from "./recent-attempts";

export function DashboardView() {
  const t = useTranslations("dashboard");
  const { data: user } = useCurrentUser();
  if (!user) return <Loading />;

  return (
    <div className="flex flex-col gap-6">
      <h1 className="text-2xl font-semibold tracking-tight">
        {t("begruessung", { name: user.display_name })}
      </h1>
      {/* P07'de gerçek ilerleme verisiyle değiştirilecek boş durum */}
      <Card>
        <CardHeader>
          <CardTitle>{t("leer.titel")}</CardTitle>
          <CardDescription>{t("leer.text")}</CardDescription>
        </CardHeader>
        <CardContent>
          <Link href="/ueben" className={buttonVariants({ size: "lg" })}>
            {t("leer.aktion")}
          </Link>
        </CardContent>
      </Card>
      <RecentAttempts />
    </div>
  );
}
