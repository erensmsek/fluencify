import { ChevronDown } from "lucide-react";
import type * as React from "react";

import { cn } from "@/lib/utils";

/** Yerel <select> (Figma 25:198 Select görünümü, form yüksekliği 44 px). */
export function NativeSelect({ className, ...props }: React.ComponentProps<"select">) {
  return (
    <span className={cn("relative inline-flex w-full", className)}>
      <select
        {...props}
        className="h-11 w-full appearance-none rounded-[10px] border border-border-strong bg-surface pr-9 pl-3 text-[15px] outline-none focus-visible:border-primary focus-visible:ring-3 focus-visible:ring-tinte-200 aria-invalid:border-destructive"
      />
      <ChevronDown
        aria-hidden
        className="pointer-events-none absolute top-1/2 right-2.5 size-4 -translate-y-1/2 text-muted-foreground"
      />
    </span>
  );
}
