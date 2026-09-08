export function SignalMeter({ score = 0, size = "md" }: { score?: number; size?: "sm" | "md" }) {
  const clamped = Math.max(0, Math.min(99, score));
  const dim = size === "sm" ? 56 : 88;
  const radius = size === "sm" ? 20 : 32;
  const circ = 2 * Math.PI * radius;
  const dash = (clamped / 100) * circ;

  return (
    <div className="flex items-center gap-3">
      <svg width={dim} height={dim} viewBox="0 0 88 88">
        <circle cx="44" cy="44" r={radius} fill="none" stroke="#25253a" strokeWidth="6" />
        <circle
          cx="44"
          cy="44"
          r={radius}
          fill="none"
          stroke="#f0b429"
          strokeWidth="6"
          strokeDasharray={`${dash} ${circ}`}
          strokeLinecap="round"
          transform="rotate(-90 44 44)"
        />
        <text x="44" y="48" textAnchor="middle" fill="#f4f1ea" fontSize={size === "sm" ? 12 : 16} fontFamily="ui-monospace">
          {clamped}
        </text>
      </svg>
      <div>
        <p className="text-[11px] uppercase tracking-[0.2em] text-amber-500">Signal</p>
        <p className="text-sm text-fog">How loud the week was</p>
      </div>
    </div>
  );
}
