import { useTranslations } from "next-intl";

export function AppFooter() {
  const t = useTranslations("footer");
  return (
    <footer className="border-t bg-canvas">
      <div className="mx-auto flex max-w-5xl flex-col gap-1 px-4 py-5 text-xs text-muted-foreground sm:flex-row sm:justify-between">
        <span>{t("text")}</span>
        <span>{t("hinweis")}</span>
      </div>
    </footer>
  );
}
