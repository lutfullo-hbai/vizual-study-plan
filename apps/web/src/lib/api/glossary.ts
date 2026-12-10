import { apiRequest } from "./client";
import type { components } from "./schema";

export type GlossaryTerm = components["schemas"]["GlossaryTermOut"];

export function glossaryTermQueryKey(slug: string, locale: string) {
  return ["glossary-term", slug, locale] as const;
}

export async function fetchGlossaryTerm(
  slug: string,
  locale: string,
): Promise<GlossaryTerm> {
  return apiRequest<GlossaryTerm>(
    `/glossary/${encodeURIComponent(slug)}?locale=${encodeURIComponent(locale)}`,
  );
}
