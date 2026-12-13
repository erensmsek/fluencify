import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { SpielView } from "./_components/spiel";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("quiz");
  return { title: t("spiel.titel") };
}

export default function Page() {
  // Telefon ekranı: menüsüz, hesap gerekmez. ?pin=123456 ile PIN önceden doldurulur.
  return (
    <Suspense fallback={<Loading />}>
      <SpielView />
    </Suspense>
  );
}
