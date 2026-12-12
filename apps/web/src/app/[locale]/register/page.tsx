import { getTranslations, setRequestLocale } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { AuthForm } from "@/components/auth/auth-form";

export default async function RegisterPage({
  params,
}: {
  params: Promise<{ locale: string }>;
}) {
  const { locale } = await params;
  setRequestLocale(locale);
  const t = await getTranslations("Auth");

  return (
    <main className="page" id="main-content">
      <div className="auth-card">
        <h1>{t("registerTitle")}</h1>
        <p className="lead">{t("registerSubtitle")}</p>
        <AuthForm mode="register" />
        <p className="auth-switch">
          {t("hasAccount")} <Link href="/login">{t("login")}</Link>
        </p>
      </div>
    </main>
  );
}
