import { BadgeCheck, Brain, Monitor, Server, Volume2, VolumeX, X } from "lucide-react";
import type { ReactNode } from "react";
import { QUICK_INFO } from "./data";
import type { Source } from "./data";
import { profile } from "./profile";
import { CoderGirl } from "./coder";
import { Activity } from "./Activity";

const SKILL_ICONS = [Monitor, Server, Brain];

const EXPERIENCE = [
  { org: "INSA", ask: "What did Fenet do during her INSA internship?" },
  { org: "Ethiopian AI Institute", ask: "What did Fenet do at the Ethiopian AI Institute?" },
];

const tagLine = (item: Source) =>
  (item.tags ?? "").split(",").map((tag) => tag.trim()).filter(Boolean).slice(0, 4).join(" \u00B7 ");

function Card({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="panel p-3 shrink-0">
      <div className="text-sm font-semibold mb-2">{title}</div>
      {children}
    </div>
  );
}

function Projects({ items, onAsk }: { items: Source[]; onAsk: (text: string) => void }) {
  return (
    <ul className="flex flex-col gap-2">
      {items.map((item) => (
        <li key={item.source}>
          <button className="text-left hover:opacity-80" onClick={() => onAsk(`Explain the architecture of ${item.title}`)}>
            <div className="text-sm font-semibold">{item.title}</div>
            <div className="text-[11px] soft">{tagLine(item)}</div>
          </button>
          {item.url && <a className="text-[11px]" style={{ color: "var(--cyan)" }} href={item.url} target="_blank" rel="noreferrer">GitHub {"\u2197"}</a>}
        </li>
      ))}
    </ul>
  );
}

type Props = {
  open: boolean;
  focusMode: boolean;
  voiceOn: boolean;
  topic: string;
  focus: Source[];
  onClose: () => void;
  onAsk: (text: string) => void;
  onVoice: () => void;
};

export function RightBar({ open, focusMode, voiceOn, topic, focus, onClose, onAsk, onVoice }: Props) {
  const projects = focus.filter((item) => item.source.startsWith("projects/"));
  const aiGroup = profile.skills.find((group) => group.label.startsWith("AI")) ?? profile.skills[0];
  const overview = !["project", "experience", "ai"].includes(topic);

  return (
    <aside
      className={`drawer-right fixed inset-y-0 right-0 z-40 w-[290px] p-3 flex flex-col gap-3 min-h-0 overflow-y-auto scroll transition-transform duration-300 lg:static lg:z-auto lg:w-[272px] lg:shrink-0 lg:p-0 lg:translate-x-0 ${
        open ? "translate-x-0" : "translate-x-full"
      } ${focusMode ? "lg:hidden" : ""}`}
    >
      <div className="lg:hidden flex justify-end">
        <button className="icon-btn" aria-label="Close profile" onClick={onClose}><X size={16} /></button>
      </div>

      <div className="panel p-2 shrink-0">
        <CoderGirl />
      </div>

      <div className="panel p-3 shrink-0">
        <div className="flex items-center gap-2 font-bold text-lg glow">
          {profile.name} <BadgeCheck size={16} style={{ color: "var(--cyan)" }} />
        </div>
        <div className="text-sm">5th Year Software Engineering Student</div>
        <div className="text-xs soft mt-1">Full Stack & AI | Creator | Innovator</div>
      </div>

      {topic === "project" && (
        <Card title="Project focus">
          {projects.length > 0
            ? <Projects items={projects} onAsk={onAsk} />
            : <div className="text-xs soft">Ask about a project and its details appear here.</div>}
        </Card>
      )}

      {topic === "experience" && (
        <Card title="Experience">
          <div className="text-xs soft mb-2">Tap one to ask what she did there.</div>
          <ul className="flex flex-col gap-2">
            {EXPERIENCE.map((entry) => (
              <li key={entry.org}>
                <button className="text-sm font-semibold text-left hover:opacity-80" onClick={() => onAsk(entry.ask)}>{entry.org}</button>
              </li>
            ))}
          </ul>
        </Card>
      )}

      {topic === "ai" && (
        <Card title="AI focus">
          <div className="flex flex-wrap gap-1.5 mb-3">
            {aiGroup.items.map((tool) => <span key={tool} className="chip text-[11px]">{tool}</span>)}
          </div>
          {projects.length > 0 && <Projects items={projects} onAsk={onAsk} />}
        </Card>
      )}

      {overview && (
        <>
          <div className="panel p-3 shrink-0">
            <div className="flex justify-between text-sm font-semibold mb-3">
              <span>Skills</span>
              <button className="text-xs" style={{ color: "var(--cyan)" }} onClick={() => onAsk("What are your technical skills?")}>View All {"\u2192"}</button>
            </div>
            <div className="flex justify-between gap-2">
              {profile.skills.map((group, i) => {
                const Icon = SKILL_ICONS[i];
                return (
                  <button key={group.label} className="flex flex-1 flex-col items-center gap-2 hover:opacity-80" onClick={() => onAsk(group.ask)}>
                    <span className="grid h-14 w-14 place-items-center rounded-full border-2" style={{ borderColor: "var(--cyan)", boxShadow: "0 0 10px var(--cyan-mid)" }}>
                      <Icon size={22} />
                    </span>
                    <span className="text-xs font-semibold">{group.label}</span>
                    <span className="text-[10px] leading-tight soft text-center">{group.items.join(" \u00B7 ")}</span>
                  </button>
                );
              })}
            </div>
          </div>

          <Card title="Quick Info">
            <ul className="flex flex-col gap-2 text-sm">
              {QUICK_INFO.map((item) => (
                <li key={item.text}>
                  <button className="flex items-center gap-2 text-left hover:opacity-80" onClick={() => onAsk(item.ask)}>
                    <item.icon size={15} className="shrink-0" /> {item.text}
                  </button>
                </li>
              ))}
            </ul>
          </Card>
        <Activity />
        </>
      )}

      <div className="panel relative p-3 pr-24 shrink-0 text-sm min-h-[72px] flex items-center glow">
        Building a smarter digital future together
        <button className={`dial ${voiceOn ? "on" : ""}`} onClick={onVoice} aria-label="Toggle voice replies" title={`Voice replies: ${voiceOn ? "on" : "off"}`}>
          {voiceOn ? <Volume2 size={22} /> : <VolumeX size={22} />}
        </button>
      </div>
    </aside>
  );
}
