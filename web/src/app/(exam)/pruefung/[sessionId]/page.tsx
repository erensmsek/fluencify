import { Suspense } from "react";

import { Loading } from "@/components/common/loading";
import { ExamShell } from "@/components/exam/exam-shell";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("pruefung");

export default function Page() {
  // ExamShell oturum kimliğini URL'den okur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <ExamShell />
    </Suspense>
  );
}
