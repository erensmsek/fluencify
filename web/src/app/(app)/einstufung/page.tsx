import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { EinstufungView } from "./einstufung-view";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("einstufung");
  return { title: t("metaTitel") };
}

export default function Page() {
  return <EinstufungView />;
}
