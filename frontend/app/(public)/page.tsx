import Link from "next/link";
import { EditionCard } from "@/components/EditionCard";
import { SubscribeForm } from "@/components/SubscribeForm";
import { TokenWindow } from "@/components/TokenWindow";
import { getArchives, getMeta } from "@/lib/api";

export const dynamic = "force-dynamic";

export default async function HomePage() {
  const [meta, editions] = await Promise.all([getMeta(), getArchives()]);
  const latest = editions[0] ?? meta?.latest_edition ?? null;

  return (
    <main>
      <section className="mx-auto grid max-w-6xl gap-12 px-6 pb-8 pt-16 lg:grid-cols-[1.2fr_0.8fr] lg:pt-24">
        <div>
          <p className="mono text-xs uppercase tracking-[0.32em] text-amber-500">
            A weekly aperture for AI
          </p>
          <h1 className="display mt-4 text-6xl leading-[0.9] text-white md:text-8xl">
            What fits
            <br />
            in the window
            <br />
            <em className="text-violet-400">this week.</em>
          </h1>
          <p className="mt-8 max-w-xl text-lg leading-8 text-fog">
            {meta?.tagline ??
              "Dense technical news, compressed into a letter, a walk, and a magazine. Eight sections. Zero scroll fatigue."}
          </p>
          <div className="mt-8">
            <SubscribeForm />
          </div>
          <div className="mt-8 flex flex-wrap gap-6 text-sm text-fog">
            <span>{meta?.editions ?? editions.length} editions filed</span>
            <span>{meta?.subscribers ?? 0} readers on the list</span>
            <span>{meta?.storage === "supabase" ? "Live store" : "Local desk"}</span>
          </div>
        </div>
        <TokenWindow />
      </section>

      <div className="rule mx-auto my-8 max-w-6xl" />

      <section className="mx-auto grid max-w-6xl gap-6 px-6 py-12 md:grid-cols-3">
        {[
          ["01 Read", "Eight fixed sections. The constraint is the craft."],
          ["02 Walk", "Jenny and Guy argue the week in about twelve minutes."],
          ["03 Keep", "A magazine PDF you can file, not another tab."],
        ].map(([title, copy]) => (
          <div key={title} className="rounded-3xl border border-white/10 p-6">
            <p className="mono text-xs text-violet-400">{title}</p>
            <p className="mt-3 text-fog">{copy}</p>
          </div>
        ))}
      </section>

      {latest && (
        <section className="mx-auto max-w-6xl px-6 py-10">
          <div className="mb-6 flex items-end justify-between">
            <div>
              <p className="mono text-xs uppercase tracking-[0.24em] text-fog">Currently in the window</p>
              <h2 className="display text-4xl text-white">Latest edition</h2>
            </div>
            <Link href="/archive" className="text-sm text-violet-300 hover:text-white">
              Entire archive →
            </Link>
          </div>
          <EditionCard edition={latest} />
        </section>
      )}
    </main>
  );
}
