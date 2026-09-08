import Link from "next/link";

const links = [
  { href: "/archive", label: "Archive" },
  { href: "/listen", label: "Listen" },
  { href: "/about", label: "The desk" },
];

export function SiteHeader({ variant = "public" }: { variant?: "public" | "admin" }) {
  return (
    <header className="sticky top-0 z-30 border-b border-white/5 bg-[#07070c]/80 backdrop-blur-xl">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
        <Link href="/" className="group flex items-center gap-3">
          <span className="grid h-8 w-8 grid-cols-4 gap-px">
            {Array.from({ length: 16 }).map((_, i) => (
              <span
                key={i}
                className="bg-violet-500/80"
                style={{ opacity: 0.25 + ((i * 17) % 8) / 12 }}
              />
            ))}
          </span>
          <span>
            <span className="block text-[10px] uppercase tracking-[0.28em] text-amber-500">
              {variant === "admin" ? "Control room" : "Sunday intelligence"}
            </span>
            <span className="display text-xl text-white">The Context Window</span>
          </span>
        </Link>
        <nav className="flex items-center gap-6 text-sm text-fog">
          {links.map((link) => (
            <Link key={link.href} href={link.href} className="transition hover:text-white">
              {link.label}
            </Link>
          ))}
          <Link
            href="/dashboard"
            className="rounded-full border border-white/10 px-3 py-1 text-xs uppercase tracking-[0.18em] text-ivory hover:border-violet-500 hover:text-white"
          >
            Run desk
          </Link>
        </nav>
      </div>
    </header>
  );
}
