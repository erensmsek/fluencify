import { useTranslations } from "next-intl";

import { PageTitle } from "@/components/layout/page-title";

/** "Bald verfügbar" boş durumu (Figma 31:160): kesikli kutu, Stimme işareti, Textmarker etiketi. */
export function ComingSoon({ title }: { title: string }) {
  const t = useTranslations("platzhalter");
  return (
    <section className="flex flex-col gap-6">
      <PageTitle title={title} subtitle={t("baldVerfuegbar")} />
      <div className="flex flex-col items-center gap-[18px] rounded-[20px] border border-dashed border-border-strong px-4 py-[72px]">
        {/* eslint-disable-next-line @next/next/no-img-element -- dekoratif SVG */}
        <img src="/brand/stimme-mark-sm.svg" alt="" aria-hidden width={114} height={76} />
        <span className="rounded-full bg-marker-subtle px-3 py-[5px] text-xs font-semibold">{t("badge")}</span>
      </div>
    </section>
  );
}
