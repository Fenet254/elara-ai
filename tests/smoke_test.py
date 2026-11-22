import re
import sys

from src.generation.flow import run_flow

EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
outcomes = []


def check(name, ok, detail=""):
    outcomes.append(ok)
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else "   -> " + str(detail)[:200]))


def ask(query, session, mode="professional"):
    return run_flow(query, mode, session)


r = ask("hey", "t-small")
check("small talk answers without sources", bool(r["response"]) and r["sources"] == [], r["sources"])
check("small talk offers three reveal buttons", len(r["options"]) == 3, r["options"])

r = ask("Tell me about her AI work", "t-ai")
check("AI question sets the ai topic", r["topic"] == "ai", r["topic"])
check("AI answer shows sources", len(r["sources"]) > 0, r["sources"])
check("AI answer is not cut off", not r["response"].rstrip().endswith("\u2026"), r["response"][-60:])

r = ask("What has she built?", "t-built")
check("built question sets the project topic", r["topic"] == "project", r["topic"])
names = ["Anomaly", "Pneumonia", "Seatbelt", "Weather", "Fayda", "WeakMate", "Budget", "Complaint", "Blog", "Spam", "Sentiment", "Emotion"]
check("project answer names real projects", sum(n.lower() in r["response"].lower() for n in names) >= 2, r["response"])

r = ask("Tell me about her experience at INSA", "t-exp")
check("experience question sets the experience topic", r["topic"] == "experience", r["topic"])

r = ask("Show her GitHub, LinkedIn and Upwork", "t-links")
check("links answer has all three links", all(x in r["response"] for x in ("github.com/Fenet254", "linkedin.com/in/", "upwork.com/freelancers")), r["response"])
check("links answer has no model sources", r["sources"] == [], r["sources"])

r = ask("How many repositories does she have?", "t-count")
check("live count goes through MCP", bool(r["sources"]) and r["sources"][0]["title"] == "GitHub live via MCP", r["sources"])
check("live count contains a number", re.search(r"\d", r["response"]) is not None, r["response"])

r = ask("What are her most recent repositories?", "t-recent")
check("recent repositories come with links", any(s.get("url") for s in r["sources"]), r["sources"])

r = ask("Can I get her CV?", "t-cv")
check("CV request asks for an area first", "Frontend" in r["options"] and r["files"] == [], r["options"])
r = ask("Frontend", "t-cv")
check("area answer produces a frontend CV file", len(r["files"]) == 1 and "Frontend" in r["files"][0]["name"], r["files"])

r = ask("Backend CV for Odaa Technologies", "t-cv2")
check("CV file name carries area and company", len(r["files"]) == 1 and "Backend" in r["files"][0]["name"] and "OdaaTechnologies" in r["files"][0]["name"], r["files"])

first = ask("Tell me a fun fact", "t-fun")
second = ask("Another fun fact", "t-fun")
check("fun facts do not repeat", first["response"] != second["response"], first["response"])

r = ask("What is her biggest weakness?", "t-fun-mode", mode="fun")
check("fun mode uses emojis", EMOJI.search(r["response"]) is not None, r["response"])

r = ask("Does she have a deployed link for the weather app?", "t-leak")
check("no placeholder text leaks", "[TODO" not in r["response"] and "DEPLOY_LINK" not in r["response"], r["response"])

r = ask("What got her excited about computers as a teenager?", "t-story")
check("paraphrased question finds her life story", any(w in r["response"] for w in ("Hello", "C++", "Grade 10", "calculator", "curios")), r["response"])

print(f"\n{sum(outcomes)} of {len(outcomes)} passed")
sys.exit(0 if all(outcomes) else 1)
