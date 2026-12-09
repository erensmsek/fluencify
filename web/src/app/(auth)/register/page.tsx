import { useTranslations } from "next-intl";

import { titleMetadata } from "@/lib/metadata";
import { RegisterForm } from "@/components/auth/register-form";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export const generateMetadata = titleMetadata("register");

export default function RegisterPage() {
  const t = useTranslations("auth.register");
  return (
    <Card className="gap-6 [--card-spacing:--spacing(7)]">
      <CardHeader>
        <CardTitle className="text-h2">{t("titel")}</CardTitle>
        <CardDescription>{t("beschreibung")}</CardDescription>
      </CardHeader>
      <CardContent>
        <RegisterForm />
      </CardContent>
    </Card>
  );
}
