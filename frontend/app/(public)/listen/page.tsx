import { AudioPlayer } from "@/components/AudioPlayer";
import { getArchives } from "@/lib/api";
import { editionLabel, formatDate } from "@/lib/format";

export const dynamic = "force-dynamic";

export default async function ListenPage() {
  const editions = (await getArchives()).filter((edition) => edition.podcast_url);

  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="mono text-xs uppercase tracking-[0.28em] text-amber-500">The walk</p>
      <h1 className="display mt-3 text-6xl text-white">Jenny and Guy, every Sunday.</h1>
      <p className="mt-4 text-fog">
        Two hosts. No list-reading. The letter turned into a conversation you can take around the block.
      </p>
      <div className="mt-12 space-y-6">
        {editions.length === 0 && <p className="text-fog">No audio filed yet.</p>}
        {editions.map((edition) => (
          <div key={edition.id} className="rounded-3xl border border-white/10 p-5">
            <p className="mono text-[11px] text-violet-400">
              {editionLabel(edition.edition_number)} · {formatDate(edition.publish_date)}
            </p>
            <h2 className="display mt-2 text-3xl text-white">{edition.title}</h2>
            <div className="mt-5">
              <AudioPlayer src={edition.podcast_url!} title={edition.title} />
            </div>
          </div>
        ))}
      </div>
    </main>
  );
}
