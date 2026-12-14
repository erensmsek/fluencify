"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useTranslations } from "next-intl";
import type { FormEvent, ReactNode } from "react";

import { errorMessage, fieldErrors } from "@/components/auth/error-message";
import { FormError } from "@/components/auth/form-error";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useRegister } from "@/lib/auth";

export function RegisterForm() {
  const t = useTranslations("auth");
  const router = useRouter();
  const register = useRegister();
  const fields = fieldErrors(register.error);

  function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    const form = new FormData(e.currentTarget);
    register.mutate(
      {
        display_name: String(form.get("display_name")),
        email: String(form.get("email")),
        password: String(form.get("password")),
      },
      // P18-T05: yeni kullanıcıya önce seviye testi teklif edilir ("Später machen" → /dashboard).
      { onSuccess: () => router.replace("/einstufung") },
    );
  }

  type FieldName = "display_name" | "email" | "password";
  const field = (name: FieldName, label: string, input: ReactNode, hint?: string) => (
    <div className="flex flex-col gap-2">
      <Label htmlFor={name}>{label}</Label>
      {input}
      {fields[name] ? (
        <p className="text-sm text-destructive">{t(`feldfehler.${name}`)}</p>
      ) : (
        hint && <p className="text-sm text-muted-foreground">{hint}</p>
      )}
    </div>
  );

  return (
    <form onSubmit={onSubmit} className="flex flex-col gap-4" noValidate>
      <FormError message={errorMessage(register.error, t)} />
      {field(
        "display_name",
        t("name"),
        <Input id="display_name" name="display_name" autoComplete="name" required maxLength={100} />,
      )}
      {field(
        "email",
        t("email"),
        <Input id="email" name="email" type="email" autoComplete="email" required />,
      )}
      {field(
        "password",
        t("passwort"),
        <Input
          id="password"
          name="password"
          type="password"
          autoComplete="new-password"
          required
          minLength={8}
        />,
        t("passwortHinweis"),
      )}
      <Button type="submit" size="lg" disabled={register.isPending}>
        {register.isPending ? t("register.laeuft") : t("register.absenden")}
      </Button>
      <p className="text-center text-sm text-muted-foreground">
        {t("register.hatKonto")}{" "}
        <Link href="/login" className="rounded-sm font-medium text-primary underline underline-offset-2 outline-none focus-visible:ring-3 focus-visible:ring-ring/50">
          {t("register.zumLogin")}
        </Link>
      </p>
    </form>
  );
}
