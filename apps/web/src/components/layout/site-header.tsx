import { getTranslations } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { LocaleSwitcher } from "./locale-switcher";
import { AuthNav } from "./auth-nav";
import { StreakChip } from "@/components/progress/streak-chip";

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
          <Link href="/roadmap">{t("roadmap")}</Link>
          <Link href="/reviews">{t("reviews")}</Link>
          <AuthNav />
        </nav>
        <StreakChip />
        <LocaleSwitcher />
      </div>
    </header>
  );
}
