import { getTranslations, setRequestLocale } from "next-intl/server";
import { Link } from "@/i18n/navigation";
import { AuthForm } from "@/components/auth/auth-form";

export default async function LoginPage({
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
        <h1>{t("loginTitle")}</h1>
        <p className="lead">{t("loginSubtitle")}</p>
        <AuthForm mode="login" />
        <p className="auth-switch">
          {t("noAccount")} <Link href="/register">{t("register")}</Link>
        </p>
      </div>
    </main>
  );
}
