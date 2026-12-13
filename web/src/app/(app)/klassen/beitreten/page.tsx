// Öğrencinin sınıfa katılma sayfası (P08-T02, akış A4). Bileşen öğretmen modülünün klasöründe.
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { KlasseBeitretenView } from "../../lehrkraft/_components/klasse-beitreten";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("lehrkraft.beitreten");
  return { title: t("titel") };
}

export default function Page() {
  return (
    <Suspense fallback={<Loading />}>
      <KlasseBeitretenView />
    </Suspense>
  );
}
