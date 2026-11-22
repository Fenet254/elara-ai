import json
import re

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
