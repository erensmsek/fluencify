import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { ErgebnisseView } from "../../_components/ergebnisse";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("lehrkraft.ergebnisse");
  return { title: t("eyebrow") };
}

export default function Page() {
  // ErgebnisseView ödev kimliğini URL'den okur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <ErgebnisseView />
    </Suspense>
  );
}
