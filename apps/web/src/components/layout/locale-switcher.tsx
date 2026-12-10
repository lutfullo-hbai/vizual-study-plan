"use client";

import { useLocale, useTranslations } from "next-intl";
import { Link, usePathname } from "@/i18n/navigation";
import { routing, type Locale } from "@/i18n/routing";

const LOCALE_NAMES: Record<Locale, string> = {
  uz: "O‘zbek",
  ru: "Русский",
  en: "English",
};

export function LocaleSwitcher() {
  const locale = useLocale();
  const pathname = usePathname();
  const t = useTranslations("Nav");

  return (
    <nav className="locale-switcher" aria-label={t("switchLanguage")}>
      {routing.locales.map((loc) => (
        <Link
          key={loc}
          href={pathname}
          locale={loc}
          aria-current={loc === locale ? "true" : undefined}
        >
          {LOCALE_NAMES[loc]}
        </Link>
      ))}
    </nav>
  );
}
