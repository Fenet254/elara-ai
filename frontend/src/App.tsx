import { ExternalLink, Globe, Mail, Maximize2, Menu, Mic, Minus, Plus, Send, User, X } from "lucide-react";
import { GithubMark, LinkedinMark } from "./icons";
import { LeftBar } from "./LeftBar";
import { RightBar } from "./RightBar";
import { Messages } from "./Messages";
import { profile } from "./profile";
import { useElara } from "./useElara";
import { ClockPill } from "./widgets";

export default function App() {
  const el = useElara();

  return (
    <div className={`${el.theme === "dark" ? "theme-dark" : "theme-light"} frame`}>
      <span className="screw" style={{ top: 3, left: 3 }} />
      <span className="screw" style={{ top: 3, right: 3 }} />
      <span className="screw" style={{ bottom: 3, left: 3 }} />
      <span className="screw" style={{ bottom: 3, right: 3 }} />

      <div className="hidden md:flex absolute top-[5px] right-7 z-20 gap-1.5">
        <button className="wbtn" onClick={el.startOver} aria-label="New chat" title="New chat"><Plus size={12} /></button>
        <button className="wbtn" onClick={() => el.setFocusMode(!el.focusMode)} aria-label="Focus mode" title="Focus mode"><Minus size={12} /></button>
        <button className="wbtn" onClick={el.toggleFullscreen} aria-label="Fullscreen" title="Fullscreen"><Maximize2 size={11} /></button>
        <button className="wbtn" onClick={el.resetView} aria-label="Reset view" title="Reset view"><X size={12} /></button>
      </div>

      <div className="screen">
        <div className="photo-bg" />
        <div className="grid-lines" />
        <div className="code-rain" />

        <div className="relative z-10 h-full w-full p-3 flex gap-3">
          {el.leftOpen && <div className="fixed inset-0 z-30 bg-black/55 md:hidden" onClick={() => el.setLeftOpen(false)} />}
          {el.rightOpen && <div className="fixed inset-0 z-30 bg-black/55 lg:hidden" onClick={() => el.setRightOpen(false)} />}

          <LeftBar
            open={el.leftOpen}
            focusMode={el.focusMode}
            activeNav={el.activeNav}
            mode={el.mode}
            theme={el.theme}
            onClose={() => el.setLeftOpen(false)}
            onPick={el.chooseNav}
            onMode={el.setMode}
            onTheme={el.flipTheme}
          />

          <main className="flex-1 min-w-0 min-h-0 flex flex-col gap-3">
            <div className="flex items-center gap-2.5 shrink-0">
              <div className="md:hidden">
                <button className="icon-btn" aria-label="Open menu" onClick={() => el.setLeftOpen(true)}><Menu size={18} /></button>
              </div>
              <a
                href={profile.portfolio}
                target="_blank"
                rel="noreferrer"
                className="panel glass-top flex-1 min-w-0 flex items-center gap-3 px-4 h-[46px] transition hover:brightness-110"
              >
                <Globe size={18} />
                <span className="text-sm font-semibold shrink-0">Portfolio</span>
                <span className="text-sm soft truncate flex-1 min-w-0">
                  {profile.portfolio.replace(/^https?:\/\//, "").replace(/\/$/, "")}
                </span>
                <ExternalLink size={16} className="soft shrink-0" />
              </a>
              <ClockPill />
              <div className="hidden sm:block">
                <a className="icon-btn" href={profile.github} target="_blank" rel="noreferrer" aria-label="GitHub"><GithubMark /></a>
              </div>
              <div className="hidden sm:block">
                <a className="icon-btn" href={profile.linkedin} target="_blank" rel="noreferrer" aria-label="LinkedIn"><LinkedinMark /></a>
              </div>
              <div className="hidden sm:block">
                <button className="icon-btn" onClick={el.openUpwork} aria-label="Upwork" title="Upwork">
                  <span className="font-extrabold italic text-[15px]">Up</span>
                </button>
              </div>
              <button className="icon-btn" onClick={el.writeEmail} aria-label="Email" title={profile.email}><Mail size={17} /></button>
              <div className="lg:hidden">
                <button className="icon-btn" aria-label="Open profile" onClick={() => el.setRightOpen(true)}><User size={18} /></button>
              </div>
            </div>

            <Messages messages={el.messages} waiting={el.waiting} bottomRef={el.bottomRef} onAsk={(text, extra) => el.ask(text, extra)} />

            <div className="panel glass flex items-center gap-3 px-4 h-[58px] shrink-0">
              <input
                value={el.draft}
                onChange={(e) => el.setDraft(e.target.value)}
                onKeyDown={(e) => e.key === "Enter" && el.ask(el.draft)}
                placeholder={el.listening ? "Listening..." : "Type your message..."}
                className="flex-1 min-w-0 bg-transparent outline-none text-[15px]"
              />
              <button
                className={`icon-btn ${el.listening ? "listening" : ""}`}
                onClick={el.startMic}
                aria-label={el.listening ? "Stop listening" : "Speak to Elara"}
              >
                <Mic size={18} />
              </button>
              <button className="send-btn" onClick={() => el.ask(el.draft)} aria-label="Send"><Send size={18} /></button>
            </div>
          </main>

          <RightBar
            open={el.rightOpen}
            focusMode={el.focusMode}
            voiceOn={el.voiceOn}
            topic={el.topic}
            focus={el.focus}
            onClose={() => el.setRightOpen(false)}
            onAsk={(text) => el.ask(text)}
            onVoice={() => el.setVoiceOn(!el.voiceOn)}
          />
        </div>
      </div>
    </div>
  );
}
