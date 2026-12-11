import type { ReactNode } from "react";

import { AuthGuard } from "@/components/auth/auth-guard";

/** Sınav düzeni (P06-T02): menü ve alt bilgi yok; üst şeridi ExamShell çizer. */
export default function ExamLayout({ children }: { children: ReactNode }) {
  return (
    <>
      <AuthGuard />
      <main className="mx-auto w-full max-w-5xl flex-1 px-4 pb-12">
        {children}
      </main>
    </>
  );
}
