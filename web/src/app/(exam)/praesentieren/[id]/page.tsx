import { Suspense } from "react";

import { Loading } from "@/components/common/loading";
import { PresentationView } from "@/components/present/presentation-view";

/** Sunum modu (P13-T04): menüsüz düzen; görev kimliği URL'den okunur. */
export default function Page() {
  return (
    <Suspense fallback={<Loading />}>
      <PresentationView />
    </Suspense>
  );
}
