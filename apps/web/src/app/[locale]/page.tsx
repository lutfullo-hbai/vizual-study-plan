import { getTranslations, setRequestLocale } from "next-intl/server";
import { Card } from "@/components/ui/card";
import { buttonClassName } from "@/components/ui/button";
import { HeroScene } from "@/components/landing/hero-scene";
import { Link } from "@/i18n/navigation";

const MODULE_IDS = ["phase-0", "phase-1", "phase-2", "phase-3"] as const;

export default async function Home({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Home");
  const tAuth = await getTranslations("Auth");
  const modules = MODULE_IDS.map((id) => ({
    id,
    title: t(`modules.${id}.title`),
    note: t(`modules.${id}.note`),
  }));

  return (
    <main className="page" id="main-content">
      <div className="hero">
        <div className="hero-layout">
          <div>
            <p className="eyebrow">{t("eyebrow")}</p>
            <h1>{t("title")}</h1>
            <p className="lead">{t("lead")}</p>
            <div className="hero-cta">
              <Link
                href="/register"
                className={buttonClassName({ size: "lg" })}
              >
                {tAuth("register")}
              </Link>
              <a
                href="#phases"
                className={buttonClassName({
                  variant: "secondary",
                  size: "lg",
                })}
              >
                {t("phases")}
              </a>
            </div>
          </div>
          <HeroScene />
        </div>
        <h2 className="phases-title" id="phases">
          {t("phases")}
        </h2>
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
