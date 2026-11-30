import { useEffect, useRef, useState } from "react";
import { API, clock, firstMessage, forSpeech } from "./data";
import type { Extra, Message, Mode, NavEntry, Source, Theme } from "./data";
import { profile } from "./profile";

export function useElara() {
  const [messages, setMessages] = useState<Message[]>(() => [firstMessage()]);
  const [draft, setDraft] = useState("");
  const [mode, setMode] = useState<Mode>("professional");
  const [waiting, setWaiting] = useState(false);
  const [activeNav, setActiveNav] = useState("New Chat");
  const [theme, setTheme] = useState<Theme>("dark");
  const [voiceOn, setVoiceOn] = useState(false);
  const [listening, setListening] = useState(false);
  const [leftOpen, setLeftOpen] = useState(false);
  const [rightOpen, setRightOpen] = useState(false);
  const [focusMode, setFocusMode] = useState(false);
  const [sessionId, setSessionId] = useState(() => crypto.randomUUID());
  const [topic, setTopic] = useState("idle");
  const [focus, setFocus] = useState<Source[]>([]);
  const bottomRef = useRef<HTMLDivElement>(null);
  const recognizerRef = useRef<any>(null);

  useEffect(() => {
    fetch(`${API}/health`).catch(() => {});
  }, []);

  useEffect(() => {
    const box = bottomRef.current?.parentElement;
    if (box) box.scrollTo({ top: box.scrollHeight, behavior: "smooth" });
  }, [messages, waiting]);

  const addElaraLine = (text: string) =>
    setMessages((prev) => [...prev, { from: "elara", text, time: clock() }]);

  const speak = (text: string, force = false) => {
    if ((!voiceOn && !force) || !("speechSynthesis" in window)) return;
    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(new SpeechSynthesisUtterance(forSpeech(text)));
  };

  const ask = async (raw: string, extra?: Extra, byVoice = false) => {
    const text = raw.trim();
    if (!text || waiting) return;
    setMessages((prev) => [...prev, { from: "me", text, time: clock() }]);
    setDraft("");
    setWaiting(true);
    setLeftOpen(false);

    let started = false;
    let finished = false;
    let streamed = "";

    const handle = (line: string) => {
      if (!line.trim()) return;
      const event = JSON.parse(line);

      if (event.token !== undefined) {
        streamed += event.token;
        if (!started) {
          started = true;
          setWaiting(false);
          setMessages((prev) => [...prev, { from: "elara", text: streamed, time: clock() }]);
        } else {
          setMessages((prev) => {
            const copy = [...prev];
            copy[copy.length - 1] = { ...copy[copy.length - 1], text: streamed };
            return copy;
          });
        }
      }

      if (event.done) {
        finished = true;
        const full = String(event.response ?? streamed);
        const finalMessage: Message = {
          from: "elara",
          text: full,
          time: clock(),
          extra,
          files: event.files ?? [],
          options: event.options ?? [],
          sources: event.sources ?? [],
        };
        setTopic(event.topic ?? "idle");
        setFocus(event.sources ?? []);
        setMessages((prev) => (started ? [...prev.slice(0, -1), finalMessage] : [...prev, finalMessage]));
        started = true;
        speak(full, byVoice);
      }
    };

    try {
      const res = await fetch(`${API}/chat/stream`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: text, mode, session_id: sessionId }),
      });
      if (!res.ok || !res.body) throw new Error(`status ${res.status}`);

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split("\n");
        buffer = lines.pop() ?? "";
        lines.forEach(handle);
      }
      if (buffer.trim()) handle(buffer);

      if (!finished && !started) addElaraLine("I didn't get a reply this time. Please try again.");
    } catch {
      addElaraLine("I can't reach my server right now. If I was asleep, give me about a minute to wake up and try again.");
    } finally {
      setWaiting(false);
    }
  };

  const startOver = () => {
    setSessionId(crypto.randomUUID());
    setMessages([firstMessage()]);
    setDraft("");
    setActiveNav("New Chat");
    setTopic("idle");
    setFocus([]);
    setLeftOpen(false);
    setRightOpen(false);
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  };

  const writeEmail = () => {
    window.location.href = `mailto:${profile.email}?subject=Hello%20Fenet`;
  };

  const openUpwork = () => {
    if (profile.upwork) window.open(profile.upwork, "_blank", "noreferrer");
    else addElaraLine("My Upwork profile link isn't set up yet. You can reach me by email in the meantime.");
  };

  const chooseNav = (entry: NavEntry) => {
    setActiveNav(entry.label);
    if (entry.label === "New Chat") startOver();
    else if (entry.label === "Contact Me") writeEmail();
    else ask(entry.ask, entry.extra);
  };

  const startMic = () => {
    if (listening) {
      recognizerRef.current?.stop();
      return;
    }
    const Recognition = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
    if (!Recognition) {
      addElaraLine("Voice input needs Chrome or Edge. This browser doesn't support it.");
      return;
    }
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();

    const recognizer = new Recognition();
    recognizerRef.current = recognizer;
    recognizer.lang = "en-US";
    recognizer.interimResults = true;
    recognizer.continuous = false;
    recognizer.maxAlternatives = 1;

    let heard = "";
    let failed = false;

    recognizer.onresult = (event: any) => {
      let text = "";
      for (let i = 0; i < event.results.length; i++) text += event.results[i][0].transcript;
      heard = text;
      setDraft(text);
    };

    recognizer.onerror = (event: any) => {
      if (event.error === "aborted") return;
      failed = true;
      const blocked = "I can't use the microphone. Click the lock icon in the address bar, allow the microphone for this site, then tap the mic again.";
      const reasons: Record<string, string> = {
        "not-allowed": blocked,
        "service-not-allowed": blocked,
        "no-speech": "I didn't hear anything. Tap the mic and speak a little closer.",
        "audio-capture": "I can't find a microphone on this device.",
        network: "Voice recognition needs an internet connection to reach the browser's speech service, and it couldn't connect. Try again in a moment.",
      };
      addElaraLine(reasons[event.error] ?? "Voice input stopped unexpectedly. Please try again.");
    };

    recognizer.onend = () => {
      setListening(false);
      recognizerRef.current = null;
      const text = heard.trim();
      if (text && !failed) ask(text, undefined, true);
      else setDraft("");
    };

    try {
      recognizer.start();
      setListening(true);
    } catch {
      setListening(false);
    }
  };

  const toggleFullscreen = () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen().catch(() => {});
  };

  const resetView = () => {
    setFocusMode(false);
    setLeftOpen(false);
    setRightOpen(false);
    if (document.fullscreenElement) document.exitFullscreen();
  };

  const flipTheme = () => setTheme(theme === "dark" ? "light" : "dark");

  return {
    messages, draft, setDraft, mode, setMode, waiting, activeNav, theme, voiceOn, setVoiceOn,
    listening, leftOpen, setLeftOpen, rightOpen, setRightOpen, focusMode, setFocusMode,
    bottomRef, topic, focus, ask, startOver, writeEmail, openUpwork, chooseNav, startMic,
    toggleFullscreen, resetView, flipTheme,
  };
}
