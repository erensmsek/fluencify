import type { ReactNode } from "react";
import { AuthGuard } from "@/components/auth/auth-guard";
import { AppFooter } from "@/components/layout/app-footer";
import { AppHeader } from "@/components/layout/app-header";

export default function AppLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <AuthGuard />
      <AppHeader />
      <main className="mx-auto w-full max-w-5xl flex-1 px-4 pt-6 pb-12 md:pt-10 md:pb-[72px]">
        {children}
      </main>
      <AppFooter />
    </>
  );
}
