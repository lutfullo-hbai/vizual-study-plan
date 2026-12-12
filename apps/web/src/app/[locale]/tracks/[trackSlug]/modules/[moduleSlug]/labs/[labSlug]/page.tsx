import { setRequestLocale } from "next-intl/server";
import { LabView } from "@/components/labs/lab-view";

export default async function LabPage({
  params,
}: {
  params: Promise<{
    locale: string;
    trackSlug: string;
    moduleSlug: string;
    labSlug: string;
  }>;
}) {
  const { locale, trackSlug, moduleSlug, labSlug } = await params;
  setRequestLocale(locale);

  return (
    <main className="page" id="main-content">
      <div className="roadmap-page">
        <LabView
          trackSlug={trackSlug}
          moduleSlug={moduleSlug}
          labSlug={labSlug}
        />
      </div>
    </main>
  );
}
