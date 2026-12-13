import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { KlasseDetailView } from "../../_components/klasse-detail";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("lehrkraft");
  return { title: t("klasse.eyebrow") };
}

export default function Page() {
  // KlasseDetailView sınıf kimliğini URL'den okur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <KlasseDetailView />
    </Suspense>
  );
}
