import { getTranslations, setRequestLocale } from "next-intl/server";
import { RoadmapMap } from "@/components/roadmap/roadmap-map";
import { AchievementsList } from "@/components/progress/achievements-list";

export default async function RoadmapPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Roadmap");

  return (
    <main className="page" id="main-content">
      <div className="roadmap-page">
        <h1>{t("title")}</h1>
        <p className="lead">{t("subtitle")}</p>
        <RoadmapMap />
        <AchievementsList />
      </div>
    </main>
  );
}
