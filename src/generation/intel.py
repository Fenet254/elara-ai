import json
import re

from google.genai import types
from langgraph.config import get_stream_writer

from src.generation import brain, cache
from src.generation.chat import AnswerError, answer_stream, available_models, client, cool_down, prepare
from src.generation.extras import REVEAL, remember

JOB_WORDS = (
    "requirements", "responsibilities", "qualifications", "we are looking", "we're looking", "you will",
    "years of experience", "about the role", "job description", "what you'll do", "nice to have", "must have", "the role",
)

PROJECT_INTEL = (
    r"\b(compare|comparison|most (?:technically )?challenging|most complex|most difficult|hardest|toughest|"
    r"architecture of|architectural|trade-?offs?|limitations? of|deep[\s-]?dive|design decisions?|"
    r"explain (?:the )?(?:architecture|design|pipeline|model))\b"
)

PROJECT_RULE = (
    "PROJECT INTELLIGENCE: the visitor wants real engineering depth about Fenet's projects. Use only facts in the documents and never invent details. "
    "If they ask to compare projects, or which project is the most challenging or hardest, start with a markdown table of the 3 to 5 most relevant projects "
    "with the columns Project, Challenge, Technologies, then explain in full paragraphs why the hardest one was hardest, citing documented facts, and name the tradeoffs. "
    "If they ask about one project, use these bold section titles in order: Overview, Architecture, Pipeline, Technologies, Decisions and tradeoffs, "
    "Challenges, Results, Limitations. For any section the documents do not cover, write 'Not documented in my notes' instead of guessing. "
    "Finish by naming the GitHub repository the visitor can open, if a link appears in the documents."
)

JOB_RULE = (
    "Compare the job description with Fenet's documented profile. Extract the 6 to 12 most important requirements from the job description. "
    "For each one set status to match when her documents show direct evidence, partial when they show related or smaller evidence, and gap when they show none. "
    "Never invent evidence. Evidence is one sentence naming the specific project, internship or experience from the documents and what she did there, or empty for a gap. "
    "Set source to the SOURCE path of the main document used, or empty. Set role to the job title if one is given."
)

LABELS = {"match": "Match", "partial": "Partial", "gap": "Gap"}


def looks_like_job(query):
    lowered = query.lower().strip()
    if lowered.startswith(("job:", "job description", "jd:", "match job")):
        return True
    return len(query) >= 350 and sum(word in lowered for word in JOB_WORDS) >= 2


def emit(text):
    try:
        write = get_stream_writer()
    except Exception:
        return
    for start in range(0, len(text), 32):
        write({"token": text[start:start + 32]})


COMMON_QUESTIONS = [
    "Tell me about Fenet",
    "Who are you?",
    "What can you do?",
    "How were you built?",
    "Do you use LangChain?",
    "How do you learn new things?",
    "What are your technical skills?",
    "Show me your projects",
    "Tell me about your journey",
    "Tell me more about your journey",
    "Tell me about your education and certifications",
    "Tell me about your education",
    "Tell me about your internships and experience",
    "What hackathons and achievements do you have?",
    "Which year of your degree are you in and when do you graduate?",
    "Tell me about your full stack and AI work",
    "Where are you based?",
    "Tell me about Fenet's frontend development experience",
    "Tell me about Fenet's backend development experience",
    "Tell me about Fenet's AI and machine learning experience",
    "What did Fenet do during her INSA internship?",
    "What did Fenet do at the Ethiopian AI Institute?",
]


def normal(text):
    return " ".join(text.lower().split())


COMMON = {normal(question) for question in COMMON_QUESTIONS} | {normal(option) for options in REVEAL.values() for option in options}


def with_cache(node):
    def wrapper(state):
        query = state["query"]
        mode = state.get("mode", "professional")
        first = not state.get("history") or normal(query) in COMMON
        if first and cache.enabled():
            hit = cache.get(query, mode)
            if hit:
                emit(hit["reply"])
                return {
                    "reply": hit["reply"],
                    "topic": hit["topic"],
                    "sources": hit["sources"],
                    "options": hit["options"],
                    "history": remember(state, hit["reply"]),
                }
        result = node(state)
        if first and cache.enabled() and result.get("sources") and result.get("topic") and not result["reply"].rstrip().endswith("\u2026"):
            cache.put(query, mode, result["reply"], result["sources"], result["topic"], result.get("options", []))
        return result

    return wrapper


def project_node(state):
    try:
        write = get_stream_writer()
    except Exception:
        write = None

    query = state["query"]
    pieces = []
    try:
        prepared = prepare(query)
        for piece in answer_stream(f"{query}\n\n{PROJECT_RULE}", state.get("mode", "professional"), state.get("history", []), prepared):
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
    return {
        "reply": reply,
        "topic": "project",
        "sources": sources,
        "options": REVEAL["project"],
        "history": remember(state, reply),
    }


def job_json(prompt):
    last_error = None
    for model in available_models():
        try:
            response = client.models.generate_content(
                model=model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    max_output_tokens=3500,
                    thinking_config=types.ThinkingConfig(thinking_level="MINIMAL"),
                ),
            )
            return json.loads(response.text)
        except Exception as error:
            last_error = error
            cool_down(model, str(error))
    raise last_error


def tidy(text):
    return re.sub(r"[|\r\n]+", " ", str(text or "")).strip()


def job_node(state):
    query = state["query"][:6000]
    try:
        context = prepare(query)[0]
        prompt = (
            f"{context}\n\nJOB DESCRIPTION:\n{query}\n\n{JOB_RULE}\n\n"
            'Return only JSON shaped like {"role": "...", "requirements": [{"requirement": "...", "status": "match", "evidence": "...", "source": "..."}]}.'
        )
        data = job_json(prompt)
        if isinstance(data, list):
            data = {"requirements": data}
        if not isinstance(data, dict):
            data = {}
    except Exception as error:
        print(f"[job error] {type(error).__name__}: {error}", flush=True)
        return {"reply": "I couldn't analyze that job description just now. Please try again in a moment."}

    items = []
    for entry in data.get("requirements", []):
        if isinstance(entry, dict) and str(entry.get("status", "")).lower() in LABELS:
            items.append({**entry, "status": str(entry["status"]).lower()})
    if not items:
        return {"reply": "I couldn't find clear requirements in that text. Paste the full job description and I'll compare it with Fenet's profile."}

    counts = {key: sum(1 for item in items if item["status"] == key) for key in LABELS}
    score = round(100 * (counts["match"] + 0.5 * counts["partial"]) / len(items))
    role = tidy(data.get("role")) or "this role"
    rows = "\n".join(
        f"| {tidy(item.get('requirement'))} | {LABELS[item['status']]} | {tidy(item.get('evidence')) or 'No documented evidence'} |"
        for item in items
    )
    gaps = [tidy(item.get("requirement")) for item in items if item["status"] == "gap"]
    reply = (
        f"**Profile match for {role}**\n\n"
        f"| Requirement | Fit | Evidence from Fenet's notes |\n|---|---|---|\n{rows}\n\n"
        f"**Coverage: {score}%** ({counts['match']} match, {counts['partial']} partial, {counts['gap']} gap out of {len(items)} requirements).\n\n"
        "Method: each requirement the job lists is checked against Fenet's documented projects and experience. A match counts 1, a partial counts 0.5, a gap counts 0. "
        "This counts documented evidence only and does not predict how she would perform."
    )
    if gaps:
        reply += "\n\n**Gaps to be upfront about:** " + "; ".join(gaps) + "."

    paths = []
    for item in items:
        path = str(item.get("source", "")).strip()
        if path in brain.META and path not in paths:
            paths.append(path)
    sources = [{"source": path, **brain.META[path]} for path in paths[:4]]
    return {
        "reply": reply,
        "topic": "skills",
        "sources": sources,
        "options": ["Get her CV", "Which project was hardest?", "Show her GitHub"],
        "history": remember(state, reply),
    }


def explain_cv(focus):
    try:
        from src.generation.cv_data import CV_DATA
        from src.generation.cv_generator import select

        kept = [project["name"] for project in select(CV_DATA, focus)["projects"]]
        left = [project for project in CV_DATA["projects"] if project["name"] not in kept]
        skipped = "; ".join(f"{project['name']} ({', '.join(project.get('tags', []))})" for project in left) or "none"
        label = "the complete CV" if focus == "general" else f"the {focus.replace('_', '/')} CV"
        return (
            f"\n\n**Why these projects:** for {label} I kept the projects tagged for that area: {', '.join(kept) or 'none'}. "
            f"Left out because they belong to other areas: {skipped}. "
            "Internships and certificates appear on every CV because they are her real experience."
        )
    except Exception as error:
        print(f"[cv explain] {type(error).__name__}: {error}", flush=True)
        return ""
