import { notFound } from "next/navigation";

import { ItemsPlayground } from "@/components/items/items-playground";

// Yalnızca geliştirme ortamında: tüm item bileşenlerini örnek verilerle gösterir (P02-T07).
export default function Page() {
  if (process.env.NODE_ENV !== "development") notFound();
  return (
    <main className="mx-auto w-full max-w-3xl px-4 py-8">
      <ItemsPlayground />
    </main>
  );
}
