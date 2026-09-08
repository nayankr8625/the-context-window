export function TokenWindow() {
  const cells = Array.from({ length: 96 }, (_, i) => {
    const lit = (i * 13 + 7) % 11 > 3;
    const delay = ((i * 37) % 24) / 10;
    return { lit, delay, accent: i % 17 === 0 };
  });

  return (
    <div className="relative overflow-hidden rounded-3xl border border-white/10 bg-black/40 p-5 shadow-glow">
      <div className="mb-4 flex items-center justify-between text-[11px] uppercase tracking-[0.22em] text-fog">
        <span>Working memory</span>
        <span className="text-amber-500">96 tokens held</span>
      </div>
      <div className="grid grid-cols-12 gap-1.5">
        {cells.map((cell, i) => (
          <span
            key={i}
            className={`token-cell h-3 rounded-sm ${
              cell.accent ? "bg-amber-500" : cell.lit ? "bg-violet-500" : "bg-white/10"
            }`}
            style={{ animationDelay: `${cell.delay}s` }}
          />
        ))}
      </div>
      <p className="mt-4 text-sm text-fog">
        Everything else was retrieved, ranked, and thrown away. That is the product.
      </p>
    </div>
  );
}
