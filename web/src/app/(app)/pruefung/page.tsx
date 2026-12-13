import { Suspense } from "react";

import { Loading } from "@/components/common/loading";
import { ExamStart } from "@/components/exam/exam-start";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("pruefung");

export default function Page() {
  // ExamStart ?speed= parametresini okur (useSearchParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <ExamStart />
    </Suspense>
  );
}
