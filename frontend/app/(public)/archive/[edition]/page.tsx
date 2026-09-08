import Link from "next/link";
import { notFound } from "next/navigation";
import { AudioPlayer } from "@/components/AudioPlayer";
import { SignalMeter } from "@/components/SignalMeter";
import { getArchive } from "@/lib/api";
import { editionLabel, formatDate } from "@/lib/format";

export const dynamic = "force-dynamic";

export default async function EditionPage({ params }: { params: { edition: string } }) {
  const editionNumber = Number(params.edition);
  if (Number.isNaN(editionNumber)) notFound();
  const edition = await getArchive(editionNumber);
  if (!edition) notFound();

  return (
    <main className="mx-auto grid max-w-6xl gap-10 px-6 py-16 lg:grid-cols-[220px_1fr]">
      <aside className="lg:sticky lg:top-24 lg:self-start">
        <p className="mono text-[11px] uppercase tracking-[0.22em] text-fog">Sections</p>
        <nav className="mt-4 space-y-2 text-sm">
          {edition.sections.map((section) => (
            <a key={section.slug} href={`#${section.slug}`} className="block text-fog hover:text-white">
              {section.name}
            </a>
          ))}
        </nav>
        <div className="mt-8">
          <SignalMeter score={edition.signal_score} size="sm" />
        </div>
      </aside>

      <article>
        <p className="mono text-xs uppercase tracking-[0.28em] text-amber-500">
          {editionLabel(edition.edition_number)} · {formatDate(edition.publish_date)}
        </p>
        <h1 className="display mt-3 text-5xl text-white md:text-6xl">{edition.title}</h1>
        {edition.week_focus && <p className="mt-4 text-lg text-violet-300">{edition.week_focus}</p>}
        <p className="mt-3 text-sm text-fog">{edition.reading_minutes} min · {edition.word_count} words</p>

        <div className="mt-8 flex flex-wrap gap-3">
          {edition.pdf_url && (
            <a
              href={edition.pdf_url}
              className="rounded-full bg-white px-4 py-2 text-sm font-medium text-ink"
            >
              Download magazine
            </a>
          )}
          <Link href="/archive" className="rounded-full border border-white/10 px-4 py-2 text-sm text-fog">
            Back to stacks
          </Link>
        </div>

        {edition.podcast_url && (
          <div className="sticky bottom-4 z-20 mt-8">
            <AudioPlayer src={edition.podcast_url} title={`The Context Window ${editionLabel(edition.edition_number)}`} />
          </div>
        )}

        <div className="mt-12 space-y-14">
          {edition.sections.map((section) => (
            <section key={section.slug} id={section.slug}>
              <p className="mono text-[11px] uppercase tracking-[0.24em] text-violet-400">{section.name}</p>
              <div className="prose-edition mt-4" dangerouslySetInnerHTML={{ __html: section.html }} />
            </section>
          ))}
        </div>
      </article>
    </main>
  );
}
