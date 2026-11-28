import json
import re
from pathlib import Path

from langgraph.config import get_stream_writer

from src.generation.chat import AnswerError, answer_stream, prepare
from src.generation.github_tools import fetch_live

TOPIC_RULES = [
    ("ai", r"\b(ai|ml|machine learning|deep learning|nlp|neural|computer vision|pytorch|tensorflow|opencv)\b"),
    ("project", r"\b(projects?|built|build|repos?|repositor\w+|architecture|elara|anomaly|pneumonia|seatbelt|spam)\b"),
    ("experience", r"\b(intern\w*|experience|insa|career|timeline|worked)\b"),
    ("skills", r"\b(skills?|stack|technolog\w+|frontend|front-end|backend|back-end|react|python)\b"),
    ("education", r"\b(education|university|degree|study|studying|certif\w*|graduat\w*)\b"),
]

REVEAL = {
    "idle": ["What has she built?", "What is she learning?", "What makes her different?"],
    "project": ["Which project was hardest?", "What tech did she use?", "Show her GitHub"],
    "ai": ["Which AI projects has she built?", "What is she researching?", "Show her projects"],
    "experience": ["What did she do at INSA?", "What did she learn there?", "Show her education"],
    "skills": ["Show her projects", "What is she learning?", "Get her CV"],
    "education": ["Her certifications", "Her hackathons", "Get her CV"],
}

GITHUB_LIVE = r"\b(repos?|repositor(?:y|ies)|commits?|pushed|recent activity|latest (?:project|repo|work|activity)|github (?:activity|stats|projects))\b"
LINKS_PATTERN = r"\b(github|linkedin|upwork|portfolio)\b"
LINKS_ASK = r"\b(link|links|profile|show|where|find|url|page|account|visit|open)\b"

LINKS = [
    ("GitHub", "https://github.com/Fenet254"),
    ("LinkedIn", "https://www.linkedin.com/in/fenet-gizaw-b47003341"),
    ("Upwork", "https://www.upwork.com/freelancers/~013ed8a6595f1cc2a8"),
    ("Portfolio", "https://portfolio-gnab.vercel.app/"),
]


def remember(state, reply):
    history = state.get("history", [])
    return (history + [["user", state["query"]], ["ai", reply]])[-12:]


def tone(state, plain, playful):
    return playful if state.get("mode") == "fun" else plain


def detect_topic(query, sources):
    lowered = query.lower()
    for name, pattern in TOPIC_RULES:
        if re.search(pattern, lowered):
            return name
    if sources and sources[0]["source"].startswith("projects/"):
        return "project"
    return "idle"


def chat_node(state):
    try:
        write = get_stream_writer()
    except Exception:
        write = None

    query = state["query"]
    pieces = []
    try:
        prepared = prepare(query)
        for piece in answer_stream(query, state.get("mode", "professional"), state.get("history", []), prepared):
            pieces.append(piece)
            if write:
                write({"token": piece})
    except AnswerError as error:
        message = str(error)
        if write:
            write({"token": message})
        return {"reply": message}

    reply = "".join(pieces).strip()
    sources = [] if prepared[2] else prepared[1]
    topic = detect_topic(query, sources)
    return {
        "reply": reply,
        "topic": topic,
        "sources": sources,
        "options": REVEAL.get(topic, REVEAL["idle"]),
        "history": remember(state, reply),
    }


def repo_sources(payload, tool):
    items = []
    if isinstance(payload, dict):
        if "repositories" in payload:
            items = payload["repositories"]
        elif "events" in payload:
            unique = {}
            for event in payload["events"]:
                unique.setdefault(event["repo"], {"name": event["repo"], "url": event["url"], "language": ""})
            items = list(unique.values())
        elif "name" in payload and "url" in payload:
            items = [payload]
    marker = {"title": "GitHub live via MCP", "source": "github-live", "category": "", "tags": "", "status": "live", "url": ""}
    repos = [
        {
            "title": item["name"],
            "source": "projects/github/" + item["name"],
            "category": "projects",
            "tags": item.get("language") or "",
            "status": "live",
            "url": item["url"],
        }
        for item in items[:3]
    ]
    return [marker] + repos


def github_node(state):
    try:
        write = get_stream_writer()
    except Exception:
        write = None

    query = state["query"]
    try:
        live = fetch_live(query)
    except Exception as error:
        print(f"[mcp error] {type(error).__name__}: {error}", flush=True)
        live = None
    if live is None:
        return chat_node(state)

    tool, args, data = live
    try:
        payload = json.loads(data)
    except ValueError:
        payload = {}
    sources = repo_sources(payload, tool)
    context = (
        f"LIVE GITHUB DATA fetched just now through the MCP tool {tool}. "
        "Answer only from it, and include the repository links from it when you mention a repository.\n"
        + data[:6000]
    )
    pieces = []
    try:
        for piece in answer_stream(query, state.get("mode", "professional"), state.get("history", []), (context, sources, False)):
            pieces.append(piece)
            if write:
                write({"token": piece})
    except AnswerError as error:
        message = str(error)
        if write:
            write({"token": message})
        return {"reply": message}

    reply = "".join(pieces).strip()
    return {
        "reply": reply,
        "topic": "project",
        "sources": sources,
        "options": REVEAL["project"],
        "history": remember(state, reply),
    }


SELF_PATTERN = r"\b(?:who (?:are|r) (?:you|u)\b|who is elara|what are you|abo+ut (?:your\s*self|you\b)|introduce (?:your\s*self|you\b)|what can you do|what do you do|how do you work|(?:how|what) (?:were|are) you (?:built|made|created)|your (?:architecture|features|capabilities|functionality|abilities))"

SELF_PATH = Path(__file__).resolve().parents[2] / "data" / "raw" / "identity" / "47_elara_system.md"

SELF_RULE = (
    "The visitor is asking about YOU, Elara. Ignore any earlier length guidance. Answer in the first person with these bold section titles, "
    "in this order, and never stop before the last one: "
    "1. Who I am and who built me. "
    "2. What I can do. "
    "3. The technologies I am built with: explain each one separately in a full paragraph and say what it does for visitors, covering "
    "the React, TypeScript, Vite and Tailwind frontend with streaming and voice, the FastAPI backend, LangGraph orchestration with its "
    "classifier, routing steps and per-visitor memory, Gemini through the google-genai SDK, the knowledge notes and how they are read, "
    "Gemini function calling (tool calling), my own MCP server and the MCP client in the backend, the GitHub sync, and the ReportLab CV generator. "
    "4. How a GitHub question works, step by step, from the visitor's message to the answer. "
    "5. How I learn new things. "
    "6. What I cannot do yet, including LangChain and the PageIndex tree, which are planned and not built. "
    "Write at least 900 words in total. Use only what the document says and never claim a capability it does not list. "
    "Never describe yourself as different from a search box, never mention keyword matching as something you avoid, "
    "and never say you cite notes or show sources."
)


def self_node(state):
    try:
        write = get_stream_writer()
    except Exception:
        write = None

    query = state["query"]
    document = SELF_PATH.read_text(encoding="utf-8-sig") if SELF_PATH.is_file() else ""
    if not document:
        return chat_node(state)

    sources = [{
        "title": "Elara technical documentation",
        "source": "identity/47_elara_system.md",
        "category": "identity",
        "tags": "elara,architecture",
        "status": "",
        "url": "",
    }]
    pieces = []
    try:
        for piece in answer_stream(f"{query}\n\n{SELF_RULE}", state.get("mode", "professional"), state.get("history", []), (document, sources, False)):
            pieces.append(piece)
            if write:
                write({"token": piece})
    except AnswerError as error:
        message = str(error)
        if write:
            write({"token": message})
        return {"reply": message}

    reply = "".join(pieces).strip()
    return {
        "reply": reply,
        "topic": "idle",
        "sources": sources,
        "options": ["What has she built?", "Show her GitHub", "Can I get her CV?"],
        "history": remember(state, reply),
    }


def links_node(state):
    lowered = state["query"].lower()
    picked = [item for item in LINKS if item[0].lower() in lowered] or LINKS
    lines = "\n".join(f"{name}: {url}" for name, url in picked)
    reply = tone(
        state,
        f"Here you go:\n{lines}",
        f"Here you go \U0001F680\n{lines}",
    )
    return {"reply": reply, "options": ["What has she built?"], "history": remember(state, reply)}
