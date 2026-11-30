import os
import re
import sys

os.environ["ANSWER_CACHE"] = "0"

from src.generation.flow import run_flow

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
outcomes = []


def check(name, ok, detail=""):
    outcomes.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "   -> " + str(detail)[:200]))


def ask(query, session, mode="professional"):
    return run_flow(query, mode, session)


def small():
    r = ask("hey", "t-small")
    check("small talk answers without sources", bool(r["response"]) and r["sources"] == [], r["sources"])
    check("small talk offers three reveal buttons", len(r["options"]) == 3, r["options"])


def topics():
    r = ask("Tell me about her AI work", "t-ai")
    check("AI question sets the ai topic", r["topic"] == "ai", r["topic"])
    check("AI answer shows sources", len(r["sources"]) > 0, r["sources"])
    check("AI answer is not cut off", not r["response"].rstrip().endswith("\u2026"), r["response"][-60:])

    r = ask("What has she built?", "t-built")
    names = ["Anomaly", "Pneumonia", "Seatbelt", "Weather", "Fayda", "WeakMate", "Budget", "Complaint", "Blog", "Spam", "Sentiment", "Emotion"]
    check("built question sets the project topic", r["topic"] == "project", r["topic"])
    check("project answer names real projects", sum(n.lower() in r["response"].lower() for n in names) >= 2, r["response"])

    r = ask("Tell me about her experience at INSA", "t-exp")
    check("experience question sets the experience topic", r["topic"] == "experience", r["topic"])

    r = ask("What got her excited about computers as a teenager?", "t-story")
    check("paraphrased question finds her life story", any(w in r["response"] for w in ("Hello", "C++", "Grade 10", "calculator", "curios", "fourteen", "14", "behind the scenes")), r["response"])


def links():
    r = ask("Show her GitHub, LinkedIn and Upwork", "t-links")
    check("links answer has all three links", all(x in r["response"] for x in ("github.com/Fenet254", "linkedin.com/in/", "upwork.com/freelancers")), r["response"])
    check("links answer has no model sources", r["sources"] == [], r["sources"])


def github():
    r = ask("How many repositories does she have?", "t-count")
    check("live count goes through MCP", bool(r["sources"]) and r["sources"][0]["title"] == "GitHub live via MCP", r["sources"])
    check("live count contains a number", re.search(r"\d", r["response"]) is not None, r["response"])

    r = ask("What are her most recent repositories?", "t-recent")
    check("recent repositories come with links", any(s.get("url") for s in r["sources"]), r["sources"])


def cv():
    r = ask("Can I get her CV?", "t-cv")
    check("CV request asks for an area first", "Frontend" in r["options"] and r["files"] == [], r["options"])
    r = ask("Frontend", "t-cv")
    check("area answer produces a frontend CV file", len(r["files"]) == 1 and "Frontend" in r["files"][0]["name"], r["files"])

    r = ask("Backend CV for Odaa Technologies", "t-cv2")
    check("CV file name carries area and company", len(r["files"]) == 1 and "Backend" in r["files"][0]["name"] and "OdaaTechnologies" in r["files"][0]["name"], r["files"])


def fun():
    first = ask("Tell me a fun fact", "t-fun")
    second = ask("Another fun fact", "t-fun")
    check("fun facts do not repeat", first["response"] != second["response"], first["response"])

    r = ask("What is her biggest weakness?", "t-fun-mode", mode="fun")
    check("fun mode uses emojis", EMOJI.search(r["response"]) is not None, r["response"])


def selfdesc():
    r = ask("Who are you?", "t-self", mode="fun")
    text = r["response"]
    check("self description is long", len(text) > 3500, len(text))
    check("self description covers every technology", all(w in text for w in ("React", "FastAPI", "LangGraph", "Gemini", "MCP", "ReportLab")), text[-300:])
    check("self description explains tool calling", "tool calling" in text.lower() or "function calling" in text.lower(), text[-300:])
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", text) if "langchain" in s.lower()]
    negated = all(re.search(r"\b(not|never|no|planned|without|isn't|don't|doesn't)\b|n't", s.lower()) for s in sentences)
    check("self description is honest about LangChain", negated, sentences)
    check("self description drops the removed lines", "search box" not in text.lower() and "transparent sourcing" not in text.lower(), text[:300])
    check("self description cites the technical documentation", bool(r["sources"]) and r["sources"][0]["title"] == "Elara technical documentation", r["sources"])


def depth():
    r = ask('"What has she built?" "Which of her projects would impress a backend recruiter, and why?" "What kind of problems does she enjoy?"', "t-depth", mode="fun")
    check("several questions get a long answer", len(r["response"]) > 1800, len(r["response"]))


def leak():
    r = ask("Does she have a deployed link for the weather app?", "t-leak")
    check("no placeholder text leaks", "[TODO" not in r["response"] and "DEPLOY_LINK" not in r["response"], r["response"])


JD = (
    "Job description: Junior AI Engineer. We are looking for a Junior AI Engineer to join our team. "
    "Responsibilities: build and evaluate machine learning models, deploy models behind APIs, work with Python and PyTorch, "
    "write clean documentation. Requirements: Python, experience with computer vision or NLP projects, REST API development, "
    "Git, and 5 years of production Kubernetes operations experience. Nice to have: experience with transformers. "
    "You will collaborate with senior engineers and the product team."
)


def project():
    r = ask("Compare her projects and tell me which one was the most technically challenging", "t-proj")
    check("comparison includes a table", "|" in r["response"] and "---" in r["response"], r["response"][:300])
    check("comparison cites notes", len(r["sources"]) > 0, r["sources"])
    r = ask("Explain the architecture of her credit card anomaly detection project", "t-proj2")
    check("deep dive has the required sections", all(w in r["response"] for w in ("Architecture", "Limitations")), r["response"][:300])
    check("deep dive is detailed", len(r["response"]) > 1500, len(r["response"]))


def job():
    r = ask(JD, "t-job")
    text = r["response"]
    check("job match shows a requirements table", "| Requirement |" in text, text[:300])
    check("job match shows coverage and method", "Coverage:" in text and "Method:" in text, text[-300:])
    check("job match flags the Kubernetes gap", "Gap" in text, text)
    check("job match is not treated as a CV request", not r["files"], r["files"])


def cvwhy():
    r = ask("Frontend CV", "t-why")
    check("CV explains why projects were chosen", "Why these projects" in r["response"] and len(r["files"]) == 1, r["response"])


GROUPS = {"small": small, "topics": topics, "links": links, "github": github, "cv": cv, "fun": fun, "self": selfdesc, "depth": depth, "leak": leak, "project": project, "job": job, "cvwhy": cvwhy}
chosen = sys.argv[1:] or list(GROUPS)
unknown = [name for name in chosen if name not in GROUPS]
if unknown:
    sys.exit("Unknown group: " + ", ".join(unknown) + ". Choose from: " + ", ".join(GROUPS))

for name in chosen:
    GROUPS[name]()

print(f"\n{sum(outcomes)} of {len(outcomes)} passed")
sys.exit(0 if all(outcomes) else 1)
