import { useTranslations } from "next-intl";

import { cn } from "@/lib/utils";

export type TdnBand = "unter3" | "3" | "4" | "5";

const BAND_CLASS: Record<TdnBand, string> = {
  unter3: "bg-tdn-unter-3 text-foreground",
  "3": "bg-tdn-3 text-foreground",
  "4": "bg-tdn-4 text-white",
  "5": "bg-tdn-5 text-white",
};

/** TDN rozeti (Figma 05 · Bileşenler › TDN Badge): bant yükseldikçe Tinte koyulaşır. */
export function TdnBadge({ band, className }: { band: TdnBand; className?: string }) {
  const t = useTranslations("tdn");
  return (
    <span className={cn("inline-flex w-fit rounded-lg px-2.5 py-[5px] text-label-s", BAND_CLASS[band], className)}>
      {t(band)}
    </span>
  );
}
