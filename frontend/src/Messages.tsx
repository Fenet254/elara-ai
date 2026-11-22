import { Download, User } from "lucide-react";
import type { RefObject } from "react";
import { API, CHIPS } from "./data";
import type { Extra, Message } from "./data";
import { JourneyCard } from "./art";
import { SmallAvatar } from "./avatar";
import { RichText } from "./widgets";

type Props = {
  messages: Message[];
  waiting: boolean;
  bottomRef: RefObject<HTMLDivElement | null>;
  onAsk: (text: string, extra?: Extra) => void;
};

export function Messages({ messages, waiting, bottomRef, onAsk }: Props) {
  return (
    <div className="panel glass flex-1 min-h-0 overflow-y-auto scroll p-5 flex flex-col gap-5">
      {messages.map((msg, i) =>
        msg.from === "elara" ? (
          <div key={i} className="flex gap-3 items-start">
            <SmallAvatar />
            <div className="min-w-0 max-w-[88%] md:max-w-[78%]">
              <div className="text-xs soft mb-1">Elara &nbsp;{msg.time}</div>
              <div className="bubble-ai px-4 py-3 text-[15px] leading-relaxed whitespace-pre-wrap break-words">
                <RichText text={msg.text} />
              </div>
              {msg.sources && msg.sources.length > 0 && (
                <div className="text-[11px] soft mt-1.5">Source: {msg.sources.map((s) => s.title).join(" \u00B7 ")}</div>
              )}
              {msg.extra === "journey" && <JourneyCard onMore={() => onAsk("Tell me more about your journey", "journey")} />}
              {msg.files?.map((file) => (
                <a key={file.url} href={`${API}${file.url}`} target="_blank" rel="noreferrer" className="chip mt-3 mr-2 inline-flex items-center gap-2">
                  <Download size={14} /> {file.name}
                </a>
              ))}
              {i === messages.length - 1 && msg.options && msg.options.length > 0 && (
                <div className="flex flex-wrap gap-2 mt-3">
                  {msg.options.map((option) => (
                    <button key={option} className="chip" onClick={() => onAsk(option)}>{option}</button>
                  ))}
                </div>
              )}
              {i === 0 && (
                <div className="flex flex-wrap gap-2 mt-3">
                  {CHIPS.map((chip) => (
                    <button key={chip.label} className="chip" onClick={() => onAsk(chip.ask, chip.extra)}>{chip.label}</button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ) : (
          <div key={i} className="flex gap-3 items-start justify-end">
            <div className="max-w-[80%] md:max-w-[70%] flex flex-col items-end">
              <div className="text-xs soft mb-1">{msg.time}</div>
              <div className="bubble-me px-4 py-2 text-[15px] whitespace-pre-wrap break-words">{msg.text}</div>
            </div>
            <div className="w-10 h-10 shrink-0 rounded-full border border-[var(--edge)] bg-[var(--field)] grid place-items-center">
              <User size={18} />
            </div>
          </div>
        )
      )}
      {waiting && (
        <div className="flex items-center gap-3">
          <SmallAvatar />
          <div className="bubble-ai px-4 py-2 text-sm">
            Elara is typing <span className="dot" /><span className="dot" /><span className="dot" />
          </div>
        </div>
      )}
      <div ref={bottomRef} />
    </div>
  );
}
