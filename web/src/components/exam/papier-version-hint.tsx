"use client";

import Link from "next/link";
import { useTranslations } from "next-intl";
import { useSyncExternalStore } from "react";

import { useCurrentUser } from "@/lib/auth";

const subscribe = () => () => {};

/** P16-T02: Katalog ve simülasyon listesinin hangi TestDaF sürümüne göre süzüldüğünü gösterir. */
export function PapierVersionHint() {
  const t = useTranslations("papier");
  const format = useCurrentUser().data?.exam_format;
  // Sunucu çiziminde kullanıcı verisi yok: ipucu yalnızca tarayıcıda çizilir (aksi halde hydration hatası).
  const client = useSyncExternalStore(subscribe, () => true, () => false);
  if (!client || !format) return null;
  return (
    <p className="text-sm text-muted-foreground">
      {t("hinweis.text", { version: t(`version.${format}`) })} ·{" "}
      <Link href="/profil" className="font-medium text-primary underline-offset-4 hover:underline">
        {t("hinweis.aendern")}
      </Link>
    </p>
  );
}
