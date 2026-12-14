"use client";

import { Presentation } from "lucide-react";
import Link from "next/link";
import { useTranslations } from "next-intl";

import { buttonVariants } from "@/components/ui/button";
import { useCurrentUser } from "@/lib/auth";

/** "Präsentieren" (P13-T04): yalnızca Lehrkraft/Admin görür; görevi sunum modunda açar. */
export function PresentButton({ taskId }: { taskId: string }) {
  const t = useTranslations("praesentation");
  const role = useCurrentUser().data?.role;
  if (role !== "lehrkraft" && role !== "admin") return null;
  return (
    <Link
      href={`/praesentieren/${encodeURIComponent(taskId)}`}
      className={buttonVariants({ variant: "outline", size: "sm", className: "self-start" })}
    >
      <Presentation />
      {t("praesentieren")}
    </Link>
  );
}
