import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { TafelView } from "../../_components/tafel";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("quiz");
  return { title: t("liste.titel") };
}

export default function Page() {
  // PIN URL'den okunur (useParams), bu yüzden Suspense içinde. Menüsüz tam ekran: (app) düzeni dışında.
  return (
    <Suspense fallback={<Loading />}>
      <TafelView />
    </Suspense>
  );
}
