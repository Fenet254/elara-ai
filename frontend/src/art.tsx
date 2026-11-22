import { useState } from "react";
import { JOURNEY_POINTS } from "./data";

function RobotDrawing({ size }: { size: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 160 160">
      <defs>
        <radialGradient id="shell" cx="38%" cy="28%">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#b9dff0" />
        </radialGradient>
      </defs>
      <rect x="46" y="92" width="58" height="44" rx="22" fill="url(#shell)" />
      <circle cx="78" cy="56" r="38" fill="url(#shell)" />
      <rect x="50" y="40" width="56" height="34" rx="17" fill="#06141d" />
      <path d="M60 56 Q66 47 72 56" stroke="#55e2f7" strokeWidth="3.5" fill="none" strokeLinecap="round" />
      <path d="M84 56 Q90 47 96 56" stroke="#55e2f7" strokeWidth="3.5" fill="none" strokeLinecap="round" />
      <path d="M69 63 Q78 70 87 63" stroke="#55e2f7" strokeWidth="2.5" fill="none" strokeLinecap="round" />
      <path d="M42 54 Q42 14 78 14 Q114 14 114 54" stroke="#55e2f7" strokeWidth="4" fill="none" />
      <rect x="34" y="44" width="12" height="24" rx="6" fill="#55e2f7" />
      <rect x="110" y="44" width="12" height="24" rx="6" fill="#55e2f7" />
    </svg>
  );
}

function RobotArt({ size }: { size: number }) {
  const [missing, setMissing] = useState(false);
  if (missing) return <RobotDrawing size={size} />;
  return <img src="/robot.png" alt="Elara" onError={() => setMissing(true)} style={{ width: size, height: size, objectFit: "contain" }} />;
}

export function SmallAvatar() {
  return (
    <div className="w-11 h-11 shrink-0 rounded-full overflow-hidden grid place-items-center border border-[var(--cyan)] bg-[#06202f] shadow-[0_0_12px_var(--cyan-mid)]">
      <RobotArt size={42} />
    </div>
  );
}

function JourneyArt() {
  const [missing, setMissing] = useState(false);
  if (!missing) {
    return <img src="/journey.png" alt="" onError={() => setMissing(true)} className="w-[112px] h-[112px] shrink-0 rounded-xl object-cover" />;
  }
  return (
    <svg width="112" height="112" viewBox="0 0 112 112" className="shrink-0 rounded-xl">
      <rect width="112" height="112" rx="12" fill="#061c2a" />
      <rect x="18" y="22" width="76" height="46" rx="5" fill="#0a3248" stroke="#55e2f7" strokeWidth="2" />
      <text x="56" y="52" textAnchor="middle" fontSize="20" fill="#55e2f7" fontFamily="monospace">&lt;/&gt;</text>
      <circle cx="56" cy="92" r="7" fill="#02090e" />
      <path d="M40 112 Q40 98 56 98 Q72 98 72 112 Z" fill="#02090e" />
    </svg>
  );
}

export function JourneyCard({ onMore }: { onMore: () => void }) {
  return (
    <div className="journey-card">
      <JourneyArt />
      <div className="flex-1 min-w-[190px]">
        <div className="font-semibold text-sm mb-2 glow">{"\u2605"} Her Journey Highlights</div>
        <ul className="flex flex-col gap-1 text-[13px]">
          {JOURNEY_POINTS.map((point) => <li key={point}>{"\u2713"} {point}</li>)}
        </ul>
        <button className="chip mt-3" onClick={onMore}>Learn More {"\u2192"}</button>
      </div>
    </div>
  );
}
