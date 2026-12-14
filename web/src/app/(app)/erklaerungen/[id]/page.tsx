import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { ErklaerungView } from "../erklaerung-view";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("erklaerungen");
  return { title: t("metaTitel") };
}

export default function Page() {
  // ErklaerungView kimliği URL'den okur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <ErklaerungView />
    </Suspense>
  );
}
