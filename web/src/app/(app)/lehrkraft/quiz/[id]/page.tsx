import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Loading } from "@/components/common/loading";

import { QuizVorschauView } from "../../_components/quiz-vorschau";

export async function generateMetadata(): Promise<Metadata> {
  const t = await getTranslations("quiz");
  return { title: t("vorschau.eyebrow") };
}

export default function Page() {
  // Quiz kimliği URL'den okunur (useParams), bu yüzden Suspense içinde.
  return (
    <Suspense fallback={<Loading />}>
      <QuizVorschauView />
    </Suspense>
  );
}
