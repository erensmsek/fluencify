import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { DeckList } from "./_components/deck-list";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("karteikarten");
  return { title: t("titel") };
}

export default function Page() {
  return <DeckList />;
}
