import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { ErklaerungenList } from "./erklaerungen-list";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("erklaerungen");
  return { title: t("metaTitel") };
}

export default function Page() {
  return <ErklaerungenList />;
}
