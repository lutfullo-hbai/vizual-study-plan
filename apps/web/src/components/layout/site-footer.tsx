import { getTranslations } from "next-intl/server";

export async function SiteFooter() {
  const t = await getTranslations("Nav");

  return (
    <footer className="site-footer">
      <div className="site-footer-inner">
        <span>{t("footer", { year: new Date().getFullYear() })}</span>
      </div>
    </footer>
  );
}
