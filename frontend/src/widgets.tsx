import { useEffect, useState } from "react";

export function RichText({ text }: { text: string }) {
  const cleaned = text.replace(/^\s*[*-]\s+/gm, "\u2022 ");
  const pieces = cleaned.split(/(\[[^\]]+\]\(https?:\/\/[^)\s]+\)|\*\*[^*]+\*\*|https?:\/\/[^\s)]+)/g);
  return (
    <>
      {pieces.map((piece, i) => {
        if (piece.startsWith("**") && piece.endsWith("**") && piece.length > 4) return <strong key={i}>{piece.slice(2, -2)}</strong>;
        const markdown = piece.match(/^\[([^\]]+)\]\((https?:\/\/[^)\s]+)\)$/);
        const href = markdown ? markdown[2] : /^https?:\/\//.test(piece) ? piece : null;
        if (href) {
          const label = markdown ? markdown[1] : piece.replace(/^https?:\/\//, "").replace(/\/$/, "");
          return (
            <a key={i} href={href} target="_blank" rel="noreferrer" className="underline" style={{ color: "var(--cyan)" }}>
              {label}
            </a>
          );
        }
        return <span key={i}>{piece}</span>;
      })}
    </>
  );
}

export function LiveClock() {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="text-center">
      <div className="neon text-[26px] leading-none tabular-nums" style={{ fontFamily: "Consolas, 'Courier New', monospace" }}>
        {now.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", second: "2-digit" })}
      </div>
      <div className="mt-2 text-sm font-semibold">{now.toLocaleDateString("en-US", { weekday: "long" })}</div>
      <div className="text-xs soft">{now.toLocaleDateString("en-US", { month: "long", day: "numeric", year: "numeric" })}</div>
    </div>
  );
}

export function SkillRing({ label, value, onClick }: { label: string; value: number; onClick: () => void }) {
  const radius = 26;
  const circumference = 2 * Math.PI * radius;
  return (
    <button onClick={onClick} className="flex flex-col items-center gap-1 hover:opacity-80" title={`Ask about ${label}`}>
      <svg width="62" height="62" viewBox="0 0 64 64">
        <circle cx="32" cy="32" r={radius} fill="none" strokeWidth="5" style={{ stroke: "var(--cyan-faint)" }} />
        <circle
          cx="32" cy="32" r={radius} fill="none" strokeWidth="5" strokeLinecap="round"
          strokeDasharray={circumference} strokeDashoffset={circumference * (1 - value / 100)}
          transform="rotate(-90 32 32)"
          style={{ stroke: "var(--cyan)", filter: "drop-shadow(0 0 4px var(--cyan))" }}
        />
        <text x="32" y="37" textAnchor="middle" fontSize="14" fill="currentColor">{value}%</text>
      </svg>
      <span className="text-xs">{label}</span>
    </button>
  );
}
