import { getArchives } from "@/lib/api";

export const revalidate = 3600; // ISR: revalidate every hour

export default async function ArchivePage() {
  const editions = await getArchives();

  return (
    <main className="max-w-3xl mx-auto px-6 py-16">
      <header className="mb-12">
        <p className="text-purple-400 text-xs font-bold tracking-widest uppercase mb-2">Archive</p>
        <h1 className="text-4xl font-bold text-white">The Context Window</h1>
        <p className="text-gray-400 mt-2">Every edition. Searchable. Forever.</p>
      </header>

      <div className="space-y-6">
        {editions.map((edition: any) => (
          <article
            key={edition.id}
            className="bg-[#1a1a2e] border border-[#2a2a4a] rounded-xl p-6 hover:border-purple-500 transition-colors"
          >
            <div className="flex items-center gap-3 mb-3">
              <span className="text-purple-400 text-xs font-bold tracking-widest">
                #{edition.edition_number}
              </span>
              <span className="text-gray-500 text-xs">
                {new Date(edition.publish_date).toLocaleDateString("en-US", {
                  year: "numeric",
                  month: "long",
                  day: "numeric",
                })}
              </span>
            </div>
            <h2 className="text-lg font-semibold text-white mb-4">{edition.title}</h2>
            <div className="flex gap-3">
              {edition.podcast_url && (
                <a
                  href={edition.podcast_url}
                  className="text-sm bg-purple-600 hover:bg-purple-700 text-white px-4 py-2 rounded-lg transition-colors"
                >
                  Listen
                </a>
              )}
              {edition.pdf_url && (
                <a
                  href={edition.pdf_url}
                  className="text-sm bg-[#2a2a4a] hover:bg-[#3a3a5a] text-gray-300 px-4 py-2 rounded-lg transition-colors"
                >
                  Download PDF
                </a>
              )}
            </div>
          </article>
        ))}
      </div>
    </main>
  );
}
