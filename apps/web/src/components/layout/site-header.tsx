import { getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { LocaleSwitcher } from "./locale-switcher";

export async function SiteHeader() {
  const t = await getTranslations("Nav");

  return (
    <header className="site-header">
      <div className="site-header-inner">
        <Link className="brand" href="/">
          Visual Academy
        </Link>
        <nav className="main-nav" aria-label={t("main")}>
          <Link href="/">{t("home")}</Link>
        </nav>
        <LocaleSwitcher />
      </div>
    </header>
  );
}
