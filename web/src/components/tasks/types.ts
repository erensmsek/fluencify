import type { ComponentType, ReactNode } from "react";

import type { ItemResult, Stimulus, TaskPublic } from "@/lib/tasks";

/** Bütün görev düzenlerinin ortak arayüzü (P03-T01). Durum TaskSolver'da tutulur. */
export type LayoutProps = {
  task: TaskPublic;
  answers: Record<string, unknown>;
  setAnswer: (itemId: string, value: unknown) => void;
  /** Gönderildi veya gönderiliyor: cevaplar değiştirilemez. */
  disabled: boolean;
  /** Gönderimden sonra item sonuçları (boşsa henüz gönderilmedi). */
  results: Map<string, ItemResult>;
  /** Uyaranı çizer (ses uyaranında sınav/alıştırma oynatıcısı dahil). */
  renderStimulus: (stimulus: Stimulus) => ReactNode;
  /** Abgeben / Nochmal üben bloğu: düzen uygun yere koyar. */
  footer: ReactNode;
  /** Sınav modu (`?modus=pruefung`): çözüm ve transkript gösterilmez (P03-T03/T04). */
  exam: boolean;
};

export type TaskLayout = {
  component: ComponentType<LayoutProps>;
  /** Görev bu düzene uyuyor mu? Uymuyorsa varsayılan düzen kullanılır (bozuk içerik ekranı kırmasın). */
  accepts: (task: TaskPublic) => boolean;
};
