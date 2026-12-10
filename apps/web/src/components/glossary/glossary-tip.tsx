"use client";

import { useId, useState, type ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { useLocale, useTranslations } from "next-intl";
import { fetchGlossaryTerm, glossaryTermQueryKey } from "@/lib/api/glossary";

export function GlossaryTip({
  term,
  children,
}: {
  term: string;
  children?: ReactNode;
}) {
  const locale = useLocale();
  const t = useTranslations("Glossary");
  const [open, setOpen] = useState(false);
  const popoverId = useId();
  const query = useQuery({
    queryKey: glossaryTermQueryKey(term, locale),
    queryFn: () => fetchGlossaryTerm(term, locale),
    enabled: open,
    retry: false,
    staleTime: 5 * 60_000,
  });

  return (
    <span
      className="glossary-tip"
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
    >
      <button
        type="button"
        className="glossary-tip-trigger"
        aria-expanded={open}
        aria-describedby={open ? popoverId : undefined}
        onClick={() => setOpen((value) => !value)}
        onFocus={() => setOpen(true)}
        onKeyDown={(event) => {
          if (event.key === "Escape") {
            setOpen(false);
          }
        }}
      >
        {children ?? term}
      </button>
      {open ? (
        <span role="tooltip" id={popoverId} className="glossary-tip-popover">
          <strong>{query.data?.term ?? children ?? term}</strong>
          <span>
            {query.isPending
              ? t("loading")
              : (query.data?.kid_definition ?? t("unavailable"))}
          </span>
        </span>
      ) : null}
    </span>
  );
}
