// `task_type` → görev düzeni (P03-T01). Yeni görev tipi = buraya yeni kayıt.
// Kayıtlı olmayan veya düzenine uymayan görevler varsayılan düzeni kullanır.

import type { TaskPublic } from "@/lib/tasks";

import { DefaultLayout } from "./default-layout";
import { hoe1Layout } from "./hoe1-layout";
import { hoe4Layout } from "./hoe4-layout";
import { hoe6Layout } from "./hoe6-layout";
import { hoe7Layout } from "./hoe7-layout";
import { les1Layout } from "./les1-layout";
import { les2Layout } from "./les2-layout";
import { les3Layout } from "./les3-layout";
import { les4Layout } from "./les4-layout";
import { les5Layout } from "./les5-layout";
import { les6Layout } from "./les6-layout";
import { les7Layout } from "./les7-layout";
import type { TaskLayout } from "./types";

const DEFAULT_LAYOUT: TaskLayout = {
  component: DefaultLayout,
  accepts: () => true,
};

export const TASK_LAYOUTS: Record<string, TaskLayout> = {
  "LES-1": les1Layout,
  "LES-2": les2Layout,
  "LES-3": les3Layout,
  "LES-4": les4Layout,
  "LES-5": les5Layout,
  "LES-6": les6Layout,
  "LES-7": les7Layout,
  "HOE-1": hoe1Layout,
  "HOE-4": hoe4Layout,
  "HOE-6": hoe6Layout,
  "HOE-7": hoe7Layout,
};

/** Görevin düzeni: kayıtlıysa ve görev ona uyuyorsa o, değilse varsayılan düzen. */
export function layoutEntry(task: TaskPublic): TaskLayout {
  const entry = TASK_LAYOUTS[task.task_type];
  return entry && entry.accepts(task) ? entry : DEFAULT_LAYOUT;
}
