import Link from "next/link";

export function SiteFooter() {
  return (
    <footer className="border-t border-white/5 mt-24">
      <div className="mx-auto flex max-w-6xl flex-col gap-6 px-6 py-10 text-sm text-fog md:flex-row md:items-end md:justify-between">
        <div>
          <p className="display text-2xl text-white">Hold the right 8%.</p>
          <p className="mt-2 max-w-md">
            The Context Window is a weekly compression engine: letter, walk, and magazine from one
            master document.
          </p>
        </div>
        <div className="flex gap-6">
          <Link href="/archive" className="hover:text-white">
            Archive
          </Link>
          <Link href="/about" className="hover:text-white">
            How it runs
          </Link>
          <Link href="/unsubscribe" className="hover:text-white">
            Leave the list
          </Link>
        </div>
      </div>
    </footer>
  );
}
