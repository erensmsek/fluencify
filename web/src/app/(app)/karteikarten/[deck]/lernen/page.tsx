import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { LearnView } from "../../_components/learn-view";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("karteikarten");
  return { title: t("titel") };
}

export default function Page() {
  // Deste kimliği URL'den okunur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <LearnView />
    </Suspense>
  );
}
