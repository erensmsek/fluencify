import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";

import { QuizListeView } from "../_components/quiz-liste";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("quiz");
  return { title: t("liste.titel") };
}

export default function Page() {
  return <QuizListeView />;
}
