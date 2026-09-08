import Link from "next/link";
import { SiteHeader } from "@/components/SiteHeader";

export default function NotFound() {
  return (
    <>
      <SiteHeader />
      <main className="mx-auto max-w-3xl px-6 py-24">
        <p className="mono text-xs uppercase tracking-[0.28em] text-amber-500">Outside the window</p>
        <h1 className="display mt-4 text-6xl text-white">This page was discarded.</h1>
        <p className="mt-4 text-fog">The desk only keeps what earns a section.</p>
        <Link href="/" className="mt-8 inline-block rounded-full bg-white px-5 py-3 text-sm text-ink">
          Return to the aperture
        </Link>
      </main>
    </>
  );
}
