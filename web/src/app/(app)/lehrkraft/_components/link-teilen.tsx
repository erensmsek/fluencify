"use client";

// Link paylaşma: link seçilebilir bir alanda görünür + büyük "Link kopieren" düğmesi.
// Kopyalama http://LAN-IP üzerinde de çalışır (yedek yol); olmazsa link seçili gösterilir ve
// "Kopieren nicht möglich – Link markieren und kopieren" yazılır. Sessiz hata yok.
import { Check, Copy } from "lucide-react";
import { useTranslations } from "next-intl";
import { useId, useRef, useState } from "react";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

import { type KopierErgebnis, imBrowserKopieren } from "../_lib/kopieren";

export function LinkTeilen({
  link,
  label,
  hinweis,
  knopf,
}: {
  link: string;
  label: string;
  hinweis?: string;
  knopf?: string;
}) {
  const t = useTranslations("lehrkraft.teilen");
  const id = useId();
  const feld = useRef<HTMLInputElement>(null);
  const [ergebnis, setErgebnis] = useState<KopierErgebnis | null>(null);

  async function kopieren() {
    const res = await imBrowserKopieren(link);
    setErgebnis(res);
    if (res === "fehler") {
      // Elle kopyalama için linki seç
      feld.current?.focus();
      feld.current?.select();
    } else {
      window.setTimeout(() => setErgebnis(null), 2500);
    }
  }

  return (
    <div className="flex flex-col gap-1.5">
      <Label htmlFor={`${id}-link`}>{label}</Label>
      <div className="flex flex-col gap-2 sm:flex-row">
        <Input
          ref={feld}
          id={`${id}-link`}
          readOnly
          value={link}
          onFocus={(e) => e.currentTarget.select()}
          className="font-mono text-sm"
          aria-describedby={`${id}-status`}
        />
        <Button type="button" onClick={kopieren} className="shrink-0">
          {ergebnis === "clipboard" || ergebnis === "execCommand" ? <Check /> : <Copy />}
          {ergebnis === "clipboard" || ergebnis === "execCommand" ? t("kopiert") : (knopf ?? t("kopieren"))}
        </Button>
      </div>
      <p id={`${id}-status`} role="status" aria-live="polite" className="min-h-5 text-sm">
        {ergebnis === "fehler" ? (
          <span className="text-error">{t("nichtMoeglich")}</span>
        ) : ergebnis ? (
          <span className="text-success">{t("kopiertLang")}</span>
        ) : (
          hinweis && <span className="text-muted-foreground">{hinweis}</span>
        )}
      </p>
    </div>
  );
}
