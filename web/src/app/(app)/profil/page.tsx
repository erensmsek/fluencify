
import { titleMetadata } from "@/lib/metadata";
import { ProfileView } from "@/components/profile/profile-view";

export const generateMetadata = titleMetadata("profil");

export default function ProfilePage() {
  return <ProfileView />;
}
