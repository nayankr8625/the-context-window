const nodes = [
  ["Researcher", "Arxiv, GitHub, the open web, Product Hunt, community pulse."],
  ["Editor", "Claude — or the desk fallback — writes the eight-section letter."],
  ["Showrunner", "Jenny and Guy argue the week. Azure Neural TTS when keys are present."],
  ["Art Director", "Magazine PDF via WeasyPrint. DALL-E panels when you want them."],
  ["Publisher", "The archive is filed. Email HTML is assembled."],
  ["Distributor", "Resend to the Sunday list, or a local outbox in demo mode."],
];

export default function AboutPage() {
  return (
    <main className="mx-auto max-w-3xl px-6 py-16">
      <p className="mono text-xs uppercase tracking-[0.28em] text-violet-400">The machine</p>
      <h1 className="display mt-3 text-6xl text-white">A newsroom with six jobs.</h1>
      <p className="mt-6 text-lg leading-8 text-fog">
        The Context Window is an automated editorial system. You give it a week focus. It gathers
        sources, writes a letter, records a walk, prints a magazine, and sends the Sunday issue.
        If a vendor key is missing, it still files a demo edition so the archive never goes dark.
      </p>
      <ol className="mt-12 space-y-6">
        {nodes.map(([title, copy], index) => (
          <li key={title} className="grid grid-cols-[64px_1fr] gap-4 border-t border-white/10 pt-6">
            <span className="mono text-violet-400">0{index + 1}</span>
            <div>
              <h2 className="text-xl text-white">{title}</h2>
              <p className="mt-2 text-fog">{copy}</p>
            </div>
          </li>
        ))}
      </ol>
      <p className="mt-12 text-fog">
        Other agents can read this publication through the Context Window MCP: list editions, pull
        the latest letter, search the archive, subscribe a reader, or trigger a run.
      </p>
    </main>
  );
}
