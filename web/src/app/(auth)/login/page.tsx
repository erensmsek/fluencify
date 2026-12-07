import { useTranslations } from "next-intl";
import { Suspense } from "react";

import { titleMetadata } from "@/lib/metadata";
import { LoginForm } from "@/components/auth/login-form";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export const generateMetadata = titleMetadata("login");

export default function LoginPage() {
  const t = useTranslations("auth.login");
  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-xl">{t("titel")}</CardTitle>
        <CardDescription>{t("beschreibung")}</CardDescription>
      </CardHeader>
      <CardContent>
        {/* useSearchParams() okuduğu için Suspense içinde olmalı */}
        <Suspense>
          <LoginForm />
        </Suspense>
      </CardContent>
    </Card>
  );
}
