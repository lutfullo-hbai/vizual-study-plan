import { getTranslations, setRequestLocale } from "next-intl/server";
import { ReviewSession } from "@/components/reviews/review-session";

export default async function ReviewsPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Reviews");

  return (
    <main className="page" id="main-content">
      <div className="roadmap-page">
        <h1>{t("title")}</h1>
        <p className="lead">{t("subtitle")}</p>
        <ReviewSession />
      </div>
    </main>
  );
}
