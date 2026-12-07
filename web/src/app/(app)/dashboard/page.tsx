
import { titleMetadata } from "@/lib/metadata";
import { DashboardView } from "@/components/dashboard/dashboard-view";

export const generateMetadata = titleMetadata("dashboard");

export default function DashboardPage() {
  return <DashboardView />;
}
