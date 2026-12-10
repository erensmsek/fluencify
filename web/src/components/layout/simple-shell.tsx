import type { ReactNode } from "react";

import { AppFooter } from "./app-footer";
import { Logo } from "./logo";

/** Oturum gerektirmeyen sade sayfa iskeleti (404, hata): logolu üst şerit + içerik + alt bilgi. */
export function SimpleShell({ children }: { children: ReactNode }) {
  return (
    <>
      <header className="border-b bg-surface">
        <div className="mx-auto flex h-14 w-full max-w-5xl items-center px-4 md:h-16">
          <Logo className="md:hidden" size="sm" />
          <Logo className="max-md:hidden" />
        </div>
      </header>
      <main className="mx-auto flex w-full max-w-5xl flex-1 flex-col justify-center px-4 py-10 md:py-16">{children}</main>
      <AppFooter />
    </>
  );
}
