// Öğrenci: "Meine Klassen" — ödevler ve sınıflar (P08-T04, akış A4). Bileşen lehrkraft/_components'te.
import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { MeineKlassenView } from "../lehrkraft/_components/meine-hausaufgaben";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("lehrkraft.meine");
  return { title: t("titel") };
}

export default function Page() {
  return <MeineKlassenView />;
}
