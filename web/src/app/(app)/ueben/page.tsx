import { Suspense } from "react";

import { Loading } from "@/components/common/loading";
import { CatalogView } from "@/components/practice/catalog-view";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("ueben");

export default function Page() {
  // CatalogView URL'deki filtreleri okur (useSearchParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <CatalogView />
    </Suspense>
  );
}
