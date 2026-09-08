import { EditionCard } from "@/components/EditionCard";
import { getArchives } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function ArchivePage({
  searchParams,
}: {
  searchParams?: { q?: string };
}) {
  const editions = await getArchives(searchParams?.q);

  return (
    <main className="mx-auto max-w-6xl px-6 py-16">
      <header className="mb-12 max-w-2xl">
        <p className="mono text-xs uppercase tracking-[0.28em] text-violet-400">The stacks</p>
        <h1 className="display mt-3 text-6xl text-white">Every Sunday, kept.</h1>
        <p className="mt-4 text-fog">
          Searchable forever. Same eight sections. No disappearing stories.
        </p>
        <form className="mt-8">
          <input
            name="q"
            defaultValue={searchParams?.q ?? ""}
            placeholder="Search a model, paper, or company"
            className="w-full max-w-lg rounded-full border border-white/10 bg-black/40 px-5 py-3 text-white outline-none placeholder:text-fog focus:border-violet-500"
          />
        </form>
      </header>
      {editions.length === 0 ? (
        <p className="text-fog">The archive is empty. Run the desk, or start the API so the pilot can file.</p>
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          {editions.map((edition) => (
            <EditionCard key={edition.id} edition={edition} />
          ))}
        </div>
      )}
    </main>
  );
}
