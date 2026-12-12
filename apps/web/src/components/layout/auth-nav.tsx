"use client";

import { useTranslations } from "next-intl";
import { useQueryClient } from "@tanstack/react-query";
import { Link } from "@/i18n/navigation";
import { useCurrentUser } from "@/hooks/use-current-user";
import { logout } from "@/lib/api/client";
import { Button } from "@/components/ui/button";

export function AuthNav() {
  const t = useTranslations("Nav");
  const tAuth = useTranslations("Auth");
  const queryClient = useQueryClient();
  const { data: user, isPending } = useCurrentUser();

  if (isPending) {
    return <span className="auth-nav" aria-hidden="true" />;
  }

  if (!user) {
    return (
      <>
        <Link href="/login">{tAuth("login")}</Link>
        <Link href="/register">{tAuth("register")}</Link>
      </>
    );
  }

  async function onLogout() {
    await logout();
    queryClient.setQueryData(["current-user"], null);
  }

  return (
    <span className="auth-nav">
      <span className="user-name" title={user.email}>
        {user.display_name}
      </span>
      <Button variant="ghost" size="sm" onClick={onLogout}>
        {t("logout")}
      </Button>
    </span>
  );
}
