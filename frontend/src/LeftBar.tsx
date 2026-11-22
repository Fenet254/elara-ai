import { Briefcase, Gamepad2, Moon, Sparkles, Sun, X } from "lucide-react";
import { NAV } from "./data";
import type { Mode, NavEntry, Theme } from "./data";
import { LiveClock } from "./widgets";

type Props = {
  open: boolean;
  focusMode: boolean;
  activeNav: string;
  mode: Mode;
  theme: Theme;
  onClose: () => void;
  onPick: (entry: NavEntry) => void;
  onMode: (mode: Mode) => void;
  onTheme: () => void;
};

export function LeftBar({ open, focusMode, activeNav, mode, theme, onClose, onPick, onMode, onTheme }: Props) {
  return (
    <aside
      className={`drawer-left fixed inset-y-0 left-0 z-40 w-[260px] p-3 flex flex-col gap-3 min-h-0 transition-transform duration-300 md:static md:z-auto md:w-[236px] md:shrink-0 md:p-0 md:translate-x-0 ${
        open ? "translate-x-0" : "-translate-x-full"
      } ${focusMode ? "md:hidden" : ""}`}
    >
      <div className="md:hidden flex justify-end">
        <button className="icon-btn" aria-label="Close menu" onClick={onClose}><X size={16} /></button>
      </div>

      <div className="panel p-3 flex items-center gap-3 shrink-0">
        <div className="w-12 h-12 shrink-0 rounded-full border border-[var(--cyan)] grid place-items-center bg-[radial-gradient(circle_at_35%_30%,#55e2f7,#0b4a66_60%,#031a28)] shadow-[0_0_14px_var(--cyan-mid)]">
          <Sparkles size={20} className="text-white" />
        </div>
        <div className="leading-tight flex-1 min-w-0">
          <div className="font-bold text-lg glow">Elara +</div>
          <div className="text-[11px] soft">Fenet's AI Portfolio</div>
        </div>
      </div>

      <nav className="panel p-2 flex-1 min-h-0 overflow-y-auto scroll flex flex-col gap-1">
        {NAV.map((entry) => (
          <button key={entry.label} className={`nav-item ${activeNav === entry.label ? "active" : ""}`} onClick={() => onPick(entry)}>
            <entry.icon size={18} /> {entry.label}
          </button>
        ))}
      </nav>

      <div className="panel p-3 shrink-0">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-semibold">Modes</span>
          <button className="switch" onClick={onTheme} aria-label="Switch light and dark theme" title="Light / dark theme">
            <Sun size={12} />
            <Moon size={12} />
            <span className={`knob ${theme === "dark" ? "right" : ""}`} />
          </button>
        </div>
        <div className="text-xs soft mb-2">Personality</div>
        <div className="flex flex-col gap-1">
          <button className={`nav-item ${mode === "professional" ? "active" : ""}`} onClick={() => onMode("professional")}>
            <Briefcase size={16} /> Professional
          </button>
          <button className={`nav-item ${mode === "fun" ? "active" : ""}`} onClick={() => onMode("fun")}>
            <Gamepad2 size={16} /> Fun Mode
          </button>
        </div>
      </div>

      <div className="panel p-4 shrink-0">
        <LiveClock />
      </div>
    </aside>
  );
}
