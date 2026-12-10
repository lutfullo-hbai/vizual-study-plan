import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card } from "@/components/ui/card";

const MODULE_IDS = ["phase-0", "phase-1", "phase-2", "phase-3"] as const;

export default async function Home({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Home");
  const modules = MODULE_IDS.map((id) => ({
    id,
    title: t(`modules.${id}.title`),
    note: t(`modules.${id}.note`),
  }));

  return (
    <main className="page" id="main-content">
      <div className="hero">
        <p className="eyebrow">{t("eyebrow")}</p>
        <h1>{t("title")}</h1>
        <p className="lead">{t("lead")}</p>
        <div className="grid">
          {modules.map((module) => (
            <Card key={module.id} className="phase-card">
              <p className="card-id">{module.title}</p>
              <h2>{module.note}</h2>
            </Card>
          ))}
        </div>
      </div>
    </main>
  );
}
