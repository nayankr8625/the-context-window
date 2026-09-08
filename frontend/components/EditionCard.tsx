import Link from "next/link";
import type { ArchiveSummary } from "@/lib/types";
import { editionLabel, formatDate } from "@/lib/format";

export function EditionCard({ edition }: { edition: ArchiveSummary }) {
  return (
    <article className="group relative overflow-hidden rounded-3xl border border-white/10 bg-paper p-6 transition hover:border-violet-500/60 hover:shadow-glow">
      <div className="flex items-center justify-between text-[11px] uppercase tracking-[0.22em] text-fog">
        <span className="text-violet-400">{editionLabel(edition.edition_number)}</span>
        <span>{formatDate(edition.publish_date)}</span>
      </div>
      <h3 className="display mt-4 text-3xl text-white group-hover:text-ivory">{edition.title}</h3>
      {edition.week_focus && <p className="mt-2 text-sm text-violet-300">{edition.week_focus}</p>}
      {edition.excerpt && <p className="mt-4 text-sm leading-6 text-fog">{edition.excerpt}</p>}
      <div className="mt-6 flex flex-wrap items-center gap-3 text-xs text-fog">
        {edition.reading_minutes ? <span>{edition.reading_minutes} min read</span> : null}
        {edition.signal_score ? <span>Signal {edition.signal_score}</span> : null}
        {edition.podcast_url ? <span>Audio filed</span> : null}
      </div>
      <div className="mt-6 flex gap-3">
        <Link
          href={`/archive/${edition.edition_number}`}
          className="rounded-full bg-white px-4 py-2 text-sm font-medium text-ink hover:bg-ivory"
        >
          Open the window
        </Link>
        {edition.pdf_url ? (
          <a
            href={edition.pdf_url}
            className="rounded-full border border-white/10 px-4 py-2 text-sm text-fog hover:text-white"
          >
            PDF
          </a>
        ) : null}
      </div>
    </article>
  );
}
