import os
import random
import re
import time
import uuid
from pathlib import Path
from typing import List, Optional, TypedDict

from langgraph.checkpoint.memory import MemorySaver
from langgraph.config import get_stream_writer
from langgraph.graph import END, START, StateGraph

from src.generation.chat import AnswerError, answer_stream
from src.generation.cv_generator import generate_cv

from src.generation.extras import GITHUB_LIVE, LINKS_ASK, LINKS_PATTERN, SELF_PATTERN, chat_node, github_node, links_node, self_node
from src.generation.intel import PROJECT_INTEL, explain_cv, job_node, looks_like_job, project_node, with_cache

CV_DIR = Path(__file__).resolve().parents[2] / "data" / "generated_cvs"
CV_DIR.mkdir(parents=True, exist_ok=True)

AREA_PATTERNS = {
    "frontend": r"\b(front[\s-]?end|ui|ux|react|vue)\b",
    "backend": r"\b(back[\s-]?end|apis?|server[\s-]?side|node(?:\.?js)?|express)\b",
    "fullstack": r"\bfull[\s-]?stack\b",
    "ai_ml": r"\b(ai|ml|machine learning|deep learning|data scien\w+|computer vision|nlp)\b",
}
WHOLE_PATTERN = r"\b(whole|complete|entire|overall|everything|all of it)\b"
CV_PATTERN = r"\b(cv|resume|résumé|curriculum vitae)\b"
NOT_COMPANY = re.compile(
    r"\b(front[\s-]?end|back[\s-]?end|full[\s-]?stack|ai|ml|cv|resume|role|roles|position|job|team|me|you|her|him|us)\b",
    re.I,
)

LABELS = {"frontend": "Frontend", "backend": "Backend", "fullstack": "FullStack", "ai_ml": "AI-ML", "whole": "Complete"}
SPOKEN = {"frontend": "frontend", "backend": "backend", "fullstack": "full-stack", "ai_ml": "AI/ML"}


FUN_PATTERN = r"\b(fun[\s-]?facts?|something (?:fun|funny|interesting)|surprise me)\b"

FUN_FACTS = [
    "Fenet's first program printed Hello, World! in C++ in Grade 10. It ran, she got so excited that she jumped out of her chair, and she has felt like a real programmer ever since.",
    "Her first real project was a calculator. Addition, subtraction and multiplication behaved. Division took almost two weeks, a lot of Googling and a pile of tutorials before it finally worked.",
    "Her first website was a To-Do app that forgot every task the moment you refreshed the page, because she hadn't learned how to store data yet.",
    "Her 2025 coding recap says she made 1,293 commits, kept a 32-day streak going, and that her most active day was Tuesday.",
    "Out of 198 teams that applied to Reboot the Earth 2025, her team Green Guardians made the final 12, after two days of working day and night on a climate idea built on AI and agriculture.",
    "She built a digital queue and token system for the Fayda National ID Hackathon in about a week, and her team made it to the virtual phase of the national competition.",
    "At INSA her mentor made the interns explain their code line by line, out loud. It felt slow at first, and now she traces every bug the same way.",
    "Her curiosity about tech started around age 14 with one question: how does clicking a link open another page? The questions got a lot harder, but they never stopped.",
]

FUN_OPENERS = [
    "Okay, here's a good one \U0001F604",
    "Fun fact incoming \U0001F680",
    "Ready for this one? \U0001F60F",
    "Alright, story time \U0001F4D6",
]

FUN_CLOSERS = [
    "Want another one? I've got more \U0001F609",
    "Another one? Just say the word \U0001F604",
    "I could do this all day \U0001F60E",
]


class State(TypedDict, total=False):
    query: str
    mode: str
    intent: str
    area: Optional[str]
    company: Optional[str]
    awaiting_area: bool
    reply: str
    files: List[dict]
    options: List[str]
    history: List[list]
    seen_facts: List[int]
    topic: str
    sources: List[dict]


def detect_area(text):
    lowered = text.lower()
    if re.search(WHOLE_PATTERN, lowered):
        return "whole"
    found = [name for name, pattern in AREA_PATTERNS.items() if re.search(pattern, lowered)]
    if "fullstack" in found or len(found) > 1:
        return "fullstack"
    return found[0] if found else None


def detect_company(text):
    parts = re.split(r"\b(?:at|for|from|with)\b", text, flags=re.I)[1:]
    for part in parts:
        chunk = re.split(r"\s+(?:and|so|but|because|since|as)\s+|[,.!?;]", part)[0].strip()
        name = " ".join(chunk.split()[:4])
        if len(name) < 2 or NOT_COMPANY.search(name):
            continue
        return name.title() if name.islower() else name
    return None


def clean_old_files(max_age=86400):
    cutoff = time.time() - max_age
    for path in CV_DIR.glob("*.pdf"):
        if path.stat().st_mtime < cutoff:
            path.unlink(missing_ok=True)


def tone(state, plain, playful):
    return playful if state.get("mode") == "fun" else plain


def remember(state, reply):
    history = state.get("history", [])
    return (history + [["user", state["query"]], ["ai", reply]])[-12:]


def classify(state):
    query = state["query"]
    if looks_like_job(query):
        return {"intent": "job", "awaiting_area": False}
    wants_cv = bool(re.search(CV_PATTERN, query, re.I))
    area = detect_area(query)
    if wants_cv and area:
        return {"intent": "make", "area": area, "company": detect_company(query) or state.get("company")}
    if wants_cv:
        return {"intent": "ask", "company": detect_company(query) or state.get("company")}
    if state.get("awaiting_area") and area:
        return {"intent": "make", "area": area}
    if re.search(FUN_PATTERN, query, re.I):
        return {"intent": "fun", "awaiting_area": False}
    if re.search(PROJECT_INTEL, query, re.I):
        return {"intent": "project", "awaiting_area": False}
    if re.search(SELF_PATTERN, query, re.I):
        return {"intent": "self", "awaiting_area": False}
    if re.search(GITHUB_LIVE, query, re.I):
        return {"intent": "github", "awaiting_area": False}
    if re.search(LINKS_PATTERN, query, re.I) and re.search(LINKS_ASK, query, re.I):
        return {"intent": "links", "awaiting_area": False}
    return {"intent": "chat", "awaiting_area": False}


def ask_area(state):
    reply = tone(
        state,
        "Fenet has worked across frontend, backend, full stack and AI/ML projects. Which area should her CV focus on? I can also send the complete CV with her whole journey.",
        "Fenet has range \U0001F604 frontend, backend, full stack and AI/ML. Which area should her CV focus on, or do you want the complete CV with her whole journey?",
    )
    return {
        "reply": reply,
        "options": ["Frontend", "Backend", "Full stack", "AI/ML", "Complete CV"],
        "awaiting_area": True,
        "history": remember(state, reply),
    }


def make_cv(state):
    area = state["area"]
    company = state.get("company")
    focus = "general" if area == "whole" else area
    token = uuid.uuid4().hex[:8]
    parts = ["Fenet_Gizaw_CV", LABELS[area], re.sub(r"[^A-Za-z0-9]", "", company or ""), token]
    filename = "_".join(part for part in parts if part) + ".pdf"
    generate_cv(str(CV_DIR / filename), role_focus=focus, company_name=company)
    clean_old_files()

    where = f" for {company}" if company else ""
    if area == "whole":
        plain = f"Here's Fenet's complete CV{where}, covering her whole journey across frontend, backend, full stack and AI/ML."
        playful = f"Here you go \U0001F389 Fenet's complete CV{where}, her whole journey in one file."
    else:
        plain = f"Here's Fenet's {SPOKEN[area]} CV{where}, with the projects, skills and certificates that fit that area."
        playful = f"Here you go \U0001F389 Fenet's {SPOKEN[area]} CV{where}, trimmed to what matters for that role."
    reply = tone(state, plain, playful) + explain_cv(focus)

    return {
        "reply": reply,
        "files": [{"name": re.sub(r"_[0-9a-f]{8}\.pdf$", ".pdf", filename), "url": f"/downloads/{filename}"}],
        "options": [],
        "awaiting_area": False,
        "company": None,
        "history": remember(state, reply),
    }





def fun_fact_node(state):
    seen = state.get("seen_facts", [])
    pool = [i for i in range(len(FUN_FACTS)) if i not in seen]
    if not pool:
        seen = []
        pool = list(range(len(FUN_FACTS)))
    pick = random.choice(pool)
    fact = FUN_FACTS[pick]
    if state.get("mode") == "fun":
        reply = f"{random.choice(FUN_OPENERS)} {fact} {random.choice(FUN_CLOSERS)}"
    else:
        reply = fact
    return {
        "reply": reply,
        "options": ["Another fun fact"],
        "seen_facts": seen + [pick],
        "awaiting_area": False,
        "history": remember(state, reply),
    }


graph = StateGraph(State)
graph.add_node("classify", classify)
graph.add_node("ask_area", ask_area)
graph.add_node("make_cv", make_cv)
graph.add_node("chat", with_cache(chat_node))
graph.add_node("fun_fact", fun_fact_node)
graph.add_node("links_node", links_node)
graph.add_node("github_node", github_node)
graph.add_node("self_node", with_cache(self_node))
graph.add_node("job_node", job_node)
graph.add_node("project_node", with_cache(project_node))
graph.add_edge(START, "classify")
graph.add_conditional_edges(
    "classify",
    lambda state: state["intent"],
    {"ask": "ask_area", "make": "make_cv", "chat": "chat", "fun": "fun_fact", "links": "links_node", "github": "github_node", "self": "self_node", "job": "job_node", "project": "project_node"},
)
for node_name in ("ask_area", "make_cv", "chat", "fun_fact", "links_node", "github_node", "self_node", "job_node", "project_node"):
    graph.add_edge(node_name, END)
flow_app = graph.compile(checkpointer=MemorySaver())


def fresh_input(query, mode):
    return {
        "query": query,
        "mode": mode,
        "intent": "",
        "area": None,
        "reply": "",
        "files": [],
        "options": [],
        "topic": "idle",
        "sources": [],
    }


def run_flow(query, mode="professional", session_id="default"):
    result = flow_app.invoke(
        fresh_input(query, mode),
        config={"configurable": {"thread_id": session_id}},
    )
    return {
        "response": result["reply"],
        "files": result.get("files", []),
        "options": result.get("options", []),
        "topic": result.get("topic", "idle"),
        "sources": result.get("sources", []),
    }


def stream_flow(query, mode="professional", session_id="default"):
    config = {"configurable": {"thread_id": session_id}}
    try:
        for kind, chunk in flow_app.stream(fresh_input(query, mode), config=config, stream_mode=["custom"]):
            if kind == "custom" and "token" in chunk:
                yield {"token": chunk["token"]}
        values = flow_app.get_state(config).values
        yield {
            "done": True,
            "response": values.get("reply", ""),
            "files": values.get("files", []),
            "options": values.get("options", []),
            "topic": values.get("topic", "idle"),
            "sources": values.get("sources", []),
        }
    except Exception as error:
        print(f"[flow error] {type(error).__name__}: {error}", flush=True)
        yield {"done": True, "response": "Something went wrong on my side. Please try again.", "files": [], "options": [], "topic": "idle", "sources": []}


if __name__ == "__main__":
    print("Elara flow test (type 'quit' to exit)\n")
    while True:
        text = input("You: ")
        if text.lower() == "quit":
            break
        out = run_flow(text, session_id="cli")
        print(f"\nElara: {out['response']}")
        if out["options"]:
            print("Options:", " | ".join(out["options"]))
        for item in out["files"]:
            print("File:", item["name"], item["url"])
        print()
