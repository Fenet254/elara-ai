import { Briefcase, Code2, Download, FolderOpen, GraduationCap, Home, Mail, MapPin, Rocket, Trophy, User } from "lucide-react";
import type { LucideIcon } from "lucide-react";

export const API: string = (import.meta.env.VITE_API_URL as string | undefined) || "http://localhost:8000";

export type Extra = "journey";
export type Mode = "professional" | "fun";
export type Theme = "dark" | "light";

export type Message = {
  from: "me" | "elara";
  text: string;
  time: string;
  extra?: Extra;
  files?: { name: string; url: string }[];
  options?: string[];
  sources?: Source[];
};

export type Source = { title: string; source: string; category?: string; tags?: string; status?: string; url?: string };

export type NavEntry = { label: string; icon: LucideIcon; ask: string; extra?: Extra };

export const NAV: NavEntry[] = [
  { label: "New Chat", icon: Home, ask: "" },
  { label: "About Me", icon: User, ask: "Tell me about Fenet" },
  { label: "Skills", icon: Code2, ask: "What are your technical skills?" },
  { label: "My Projects", icon: FolderOpen, ask: "Show me your projects" },
  { label: "My Journey", icon: Rocket, ask: "Tell me about your journey", extra: "journey" },
  { label: "Experience", icon: Briefcase, ask: "Tell me about your internships and experience" },
  { label: "Education", icon: GraduationCap, ask: "Tell me about your education and certifications" },
  { label: "Achievements", icon: Trophy, ask: "What hackathons and achievements do you have?" },
  { label: "Contact Me", icon: Mail, ask: "" },
  { label: "Resume", icon: Download, ask: "Can I get her CV?" },
];

export const CHIPS: { label: string; ask: string; extra?: Extra }[] = [
  { label: "About Fenet", ask: "Tell me about Fenet" },
  { label: "Her Skills", ask: "What are your technical skills?" },
  { label: "View Projects", ask: "Show me your projects" },
  { label: "Her Journey", ask: "Tell me about your journey", extra: "journey" },
  { label: "Fun Fact \u{1F609}", ask: "Tell me a fun fact" },
];

export const QUICK_INFO: { icon: LucideIcon; text: string; ask: string }[] = [
  { icon: GraduationCap, text: "Jimma University", ask: "Tell me about your education" },
  { icon: User, text: "5th Year Software Engineering Student", ask: "Which year of your degree are you in and when do you graduate?" },
  { icon: Code2, text: "Full Stack & AI", ask: "Tell me about your full stack and AI work" },
  { icon: MapPin, text: "Jimma, Ethiopia", ask: "Where are you based?" },
];

export const JOURNEY_POINTS = [
  "Software Engineering Student (5th Year)",
  "Full Stack & AI Developer",
  "Internships: Ethiopian AI Institute & INSA",
  "Hackathons: Fayda ID, Reboot the Earth, Gebeta Voice",
  "Projects: Elara, Fraud Detection, and more...",
];

export const clock = () => new Date().toLocaleTimeString("en-US", { hour: "numeric", minute: "2-digit" });

let lastGreeting = -1;

export const firstMessage = (): Message => {
  const hour = new Date().getHours();
  const part = hour < 12 ? "Good morning" : hour < 18 ? "Good afternoon" : "Good evening";
  const openers = [
    `${part}! \u{1F44B}`,
    "Hey there! \u{1F44B}",
    `${part}, and welcome!`,
    "Hi, welcome! \u{1F499}",
    "Nice to see you here!",
  ];
  const bodies = [
    "I'm Elara, Fenet's AI digital twin. Ask me about her projects, skills, internships, or anything else about her work.",
    "I'm Elara. I can walk you through Fenet's projects, her journey, and her experience, or send you her CV.",
    "I'm Elara, here to help you get to know Fenet and what she builds. Where would you like to start?",
    "I'm Elara, Fenet's AI assistant. Curious about her AI work, her web projects, or her hackathons? Just ask.",
    "I'm Elara. Hiring, collaborating, or just curious? I can tell you about Fenet's work and share a CV tailored to a role.",
  ];
  let pick = Math.floor(Math.random() * bodies.length);
  if (pick === lastGreeting) pick = (pick + 1) % bodies.length;
  lastGreeting = pick;
  const opener = openers[Math.floor(Math.random() * openers.length)];
  return { from: "elara", time: clock(), text: `${opener}\n${bodies[pick]}` };
};

export const forSpeech = (text: string) =>
  text
    .replace(/\*\*/g, "")
    .replace(/[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/gu, "")
    .replace(/^\s*[\u2022*-]\s+/gm, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 600);
