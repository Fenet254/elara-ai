import { useEffect, useState } from "react";
import type { ReactNode } from "react";

function Inline({ text }: { text: string }) {
  const pieces = text.split(/(\[[^\]]+\]\(https?:\/\/[^)\s]+\)|\*\*[^*]+\*\*|https?:\/\/[^\s)]+)/g);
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

const isRow = (line: string) => /^\s*\|.*\|\s*$/.test(line);
const isDivider = (line: string) => /^[\s|:-]+$/.test(line) && line.includes("-") && line.includes("|");
const cells = (line: string) => line.trim().replace(/^\|/, "").replace(/\|$/, "").split("|").map((cell) => cell.trim());

export function RichText({ text }: { text: string }) {
  const lines = text.replace(/^\s*[*-]\s+/gm, "\u2022 ").split("\n");
  const blocks: ReactNode[] = [];
  let buffer: string[] = [];
  let i = 0;

  const flush = () => {
    if (buffer.length > 0) {
      blocks.push(<span key={`t${blocks.length}`}><Inline text={buffer.join("\n")} /></span>);
      buffer = [];
    }
  };

  while (i < lines.length) {
    if (isRow(lines[i]) && i + 1 < lines.length && isDivider(lines[i + 1])) {
      flush();
      const head = cells(lines[i]);
      const rows: string[][] = [];
      i += 2;
      while (i < lines.length && isRow(lines[i])) {
        rows.push(cells(lines[i]));
        i += 1;
      }
      blocks.push(
        <div key={`b${blocks.length}`} className="overflow-x-auto my-2">
          <table className="text-[13px] border-collapse">
            <thead>
              <tr>{head.map((cell, c) => <th key={c} className="text-left px-3 py-1.5 border-b border-[var(--edge)] font-semibold"><Inline text={cell} /></th>)}</tr>
            </thead>
            <tbody>
              {rows.map((row, r) => (
                <tr key={r}>{row.map((cell, c) => <td key={c} className="px-3 py-1.5 border-b border-[var(--edge)] align-top"><Inline text={cell} /></td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
      );
    } else {
      buffer.push(lines[i]);
      i += 1;
    }
  }
  flush();
  return <>{blocks}</>;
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


export function ClockPill() {
  const [now, setNow] = useState(() => new Date());

  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="panel glass-top hidden sm:flex shrink-0 flex-col items-center justify-center px-4 h-[46px] leading-tight">
      <span className="neon text-[15px] tabular-nums" style={{ fontFamily: "Consolas, 'Courier New', monospace" }}>
        {now.toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit", second: "2-digit" })}
      </span>
      <span className="text-[10px] soft">
        {now.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric", year: "numeric" })}
      </span>
    </div>
  );
}
