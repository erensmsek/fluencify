import type { ReactNode } from "react";
import type { Metadata } from "next";
import { Bricolage_Grotesque, Geist, Geist_Mono, Literata } from "next/font/google";
import { NextIntlClientProvider } from "next-intl";
import { getTranslations } from "next-intl/server";

import { Providers } from "@/components/providers";
import "./globals.css";

// Figma 04 · Tipografi: başlık Bricolage Grotesque, gövde Geist, okuma metni Literata.
// latin-ext: ü/ö/ä/ß latin'de var, Türkçe adlar (ş, ğ, ı) için latin-ext gerekir.
const geist = Geist({ variable: "--font-geist", subsets: ["latin", "latin-ext"] });
const geistMono = Geist_Mono({ variable: "--font-geist-mono", subsets: ["latin"] });
const bricolage = Bricolage_Grotesque({
  variable: "--font-bricolage",
  subsets: ["latin", "latin-ext"],
});
const literata = Literata({ variable: "--font-literata", subsets: ["latin", "latin-ext"] });

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("app");
  return {
    title: { default: t("name"), template: `%s · ${t("name")}` },
    description: t("beschreibung"),
  };
}

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="de" className={`${geist.variable} ${geistMono.variable} ${bricolage.variable} ${literata.variable} h-full antialiased`}>
      <body className="flex min-h-full flex-col bg-background text-foreground">
        <NextIntlClientProvider>
          <Providers>{children}</Providers>
        </NextIntlClientProvider>
      </body>
    </html>
  );
}
