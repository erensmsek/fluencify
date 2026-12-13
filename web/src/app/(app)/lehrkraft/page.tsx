import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { LehrkraftView } from "./_components/lehrkraft-view";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("lehrkraft");
  return { title: t("titel") };
}

export default function Page() {
  return <LehrkraftView />;
}
