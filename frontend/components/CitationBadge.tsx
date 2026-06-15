import type { Source } from "@/lib/api";

type CitationBadgeProps = {
  source: Source;
};

export function CitationBadge({ source }: CitationBadgeProps) {
  const label =
    source.page != null
      ? `${source.source} · p. ${source.page}`
      : source.source;

  const href = source.source.startsWith("http") ? source.source : undefined;

  const className =
    "inline-flex max-w-full items-center rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs text-emerald-700 dark:text-emerald-300";

  if (href) {
    return (
      <a
        href={href}
        target="_blank"
        rel="noreferrer"
        className={`${className} hover:bg-emerald-500/20`}
        title={source.snippet}
      >
        {label}
      </a>
    );
  }

  return (
    <span className={className} title={source.snippet}>
      {label}
    </span>
  );
}
