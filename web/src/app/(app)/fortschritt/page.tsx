import { ProgressView } from "@/components/progress/progress-view";
import { titleMetadata } from "@/lib/metadata";

export const generateMetadata = titleMetadata("fortschritt");

export default function Page() {
  return <ProgressView />;
}
