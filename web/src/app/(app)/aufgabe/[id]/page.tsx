import { Suspense } from "react";

import { Loading } from "@/components/common/loading";
import { TaskView } from "@/components/practice/task-view";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("aufgabe");

export default function Page() {
  // TaskView görev kimliğini URL'den okur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <TaskView />
    </Suspense>
  );
}
