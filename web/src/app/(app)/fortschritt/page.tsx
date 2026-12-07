import { useTranslations } from "next-intl";

import { titleMetadata } from "@/lib/metadata";
import { ComingSoon } from "@/components/common/coming-soon";

export const generateMetadata = titleMetadata("fortschritt");

export default function Page() {
  const t = useTranslations("nav");
  return <ComingSoon title={t("fortschritt")} />;
}
