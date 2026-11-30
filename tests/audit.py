import json
import os
import re
import sys
from pathlib import Path

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0, str(ROOT))

rows = []


def read(path):
    file = ROOT / path
    return file.read_text(encoding="utf-8-sig", errors="ignore") if file.is_file() else ""


def has(path, *needles):
    text = read(path)
    return bool(text) and all(needle in text for needle in needles)


def lacks(path, *needles):
    text = read(path)
    return bool(text) and not any(needle in text for needle in needles)


def record(group, name, ok, note=""):
    rows.append((group, name, ok, note))


record("Flow and backend", "LangGraph routes: self, github, links, job, project, fun", has("src/generation/flow.py", '"self": "self_node"', '"github": "github_node"', '"links": "links_node"', '"job": "job_node"', '"project": "project_node"', '"fun": "fun_fact"'))
record("Flow and backend", "Streaming chat, CV downloads and activity feed endpoints", has("src/api/main.py", "/chat/stream", "/downloads/", "/activity"))
record("Flow and backend", "Per-visitor daily limit", has("src/api/main.py", "DAILY_QUESTION_LIMIT"))
record("Flow and backend", "Scheduled GitHub sync", has("src/api/main.py", "def sync_loop"))
record("Flow and backend", "Answer cache", has("src/generation/cache.py", "def get", "def put"))
record("Flow and backend", "Model chain with cooldown", has("src/generation/chat.py", "def available_models", "def cool_down"))
record("Flow and backend", "Routed knowledge mode", has("src/generation/router.py", "def pick") and has("src/generation/brain.py", "def knowledge_mode"))
record("Flow and backend", "Model names its sources", has("src/generation/chat.py", "def split_header"))
record("Flow and backend", "Placeholder lines filtered from notes", has("src/generation/brain.py", '"[TODO"'))

server = read("src/mcp_server/github_server.py")
tools = set(re.findall(r"@mcp\.tool\(\)\s+def (\w+)", server))
declared = set(re.findall(r'"name": "(\w+)"', read("src/generation/github_tools.py")))
record("Tool calling and MCP", "MCP server exposes the four tools", tools == {"repo_count", "list_repos", "get_repo", "recent_activity"}, ", ".join(sorted(tools)))
record("Tool calling and MCP", "Gemini tool declarations match the MCP tools", declared == tools, ", ".join(sorted(declared)))
record("Tool calling and MCP", "Function calling is forced", has("src/generation/github_tools.py", "FunctionCallingConfig", 'mode="ANY"'))
record("Tool calling and MCP", "MCP client runs over stdio", has("src/generation/mcp_client.py", "stdio_client", "call_tool"))
record("Tool calling and MCP", "Exclude list in server and sync", has("src/mcp_server/github_server.py", "EXCLUDE") and has("src/ingestion/github_sync.py", "EXCLUDE"))

try:
    from src.generation.cv_data import CV_DATA
    from src.generation.cv_generator import select

    for area in ("frontend", "backend", "fullstack", "ai_ml"):
        projects = select(CV_DATA, area)["projects"]
        ok = bool(projects) and all(area in item.get("tags", []) for item in projects)
        record("CVs", f"{area} CV holds only {area} projects", ok, ", ".join(item["name"] for item in projects))
except Exception as error:
    record("CVs", "CV selection loads", False, f"{type(error).__name__}: {error}")
photo = [name for name in ("photo.jpg", "photo.jpeg", "photo.png") if (ROOT / "assets" / name).is_file()]
record("CVs", "Photo for the CV header", bool(photo), photo[0] if photo else "save it as assets\\photo.jpg")
record("CVs", "Explanation under the generated CV", has("src/generation/intel.py", "def explain_cv"))

try:
    from src.generation import brain

    record("Knowledge", "Notes load", len(brain.META) > 0, f"{len(brain.META)} documents, about {brain.BRAIN_TOKENS} tokens, mode {brain.knowledge_mode()}")
except Exception as error:
    record("Knowledge", "Notes load", False, f"{type(error).__name__}: {error}")
record("Knowledge", "Elara's own technical document", (ROOT / "data" / "raw" / "identity" / "47_elara_system.md").is_file())
github_notes = list((ROOT / "data" / "raw" / "github").glob("*.md"))
record("Knowledge", "GitHub notes synced", len(github_notes) > 0, f"{len(github_notes)} notes" if github_notes else "run: python -m src.ingestion.github_sync")
flagged = [path.name for path in (ROOT / "data" / "raw").rglob("*.md") if "review_required: true" in path.read_text(encoding="utf-8-sig", errors="ignore")]
record("Knowledge", f"Notes still marked review_required: {len(flagged)}", None, ", ".join(flagged[:6]))

web = "frontend/src/"
record("Interface", "Elara avatar in the chat", has(web + "avatar.tsx", "elara-orbit") and has(web + "Messages.tsx", "./avatar"))
record("Interface", "Skills as categories, no percentages", has(web + "profile.ts", "items:") and lacks(web + "profile.ts", "value:"))
record("Interface", "Coder image with animated code", (ROOT / "frontend" / "public" / "coder.jpg").is_file() and has(web + "coder.tsx", "coder-monitor"))
record("Interface", "Right panel adapts: project, experience, AI", has(web + "RightBar.tsx", "Project focus", "AI focus", 'title="Experience"'))
record("Interface", "Source line under answers", has(web + "Messages.tsx", "Source:"))
record("Interface", "Reveal buttons under answers", has(web + "Messages.tsx", "msg.options"))
record("Interface", "Tables render in the chat", has(web + "widgets.tsx", "isDivider"))
record("Interface", "Markdown links are clickable", has(web + "widgets.tsx", "markdown"))
record("Interface", "Live GitHub activity in the left sidebar", has(web + "LeftBar.tsx", "<Activity />"))
record("Interface", "Clock next to the portfolio bar", has(web + "App.tsx", "<ClockPill />"))
record("Interface", "Voice input and spoken answers", has(web + "useElara.ts", "SpeechRecognition", "speechSynthesis"))
record("Interface", "Old wording removed", lacks(web + "data.ts", "AI & Cyber Security") and has(web + "data.ts", "5th Year Software Engineering Student"))
record("Interface", "GitHub, LinkedIn, Upwork and portfolio links", has(web + "profile.ts", "github.com/Fenet254", "linkedin.com", "upwork.com", "portfolio-gnab"))
record("Tests", "Tests bypass the answer cache", has("tests/smoke_test.py", 'os.environ["ANSWER_CACHE"] = "0"'))

python_files = [path for path in (ROOT / "src").rglob("*.py")]
python_text = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in python_files).lower()
web_text = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in (ROOT / "frontend" / "src").rglob("*.ts*")).lower()
record("Not built", "LangChain in the code", None, "FOUND" if re.search(r"^\s*(from|import) langchain", python_text, re.M) else "NOT BUILT")
record("Not built", "PageIndex in the code", None, "FOUND" if re.search(r"^\s*(from|import) pageindex", python_text, re.M) else "NOT BUILT")
record("Not built", "Project screenshots in answers", None, "FOUND" if "screenshot" in web_text else "NOT BUILT")

env = dotenv_values(ROOT / ".env")
for key in ("KNOWLEDGE_MODE", "ANSWER_CACHE", "AUTO_SYNC", "DAILY_QUESTION_LIMIT", "GEMINI_MODELS", "SYNC_HOURS"):
    record("Settings", f"{key} = {env.get(key, '(not set)')}", None)
for key in ("GEMINI_API_KEY", "GITHUB_TOKEN"):
    record("Settings", f"{key} is " + ("set" if env.get(key) else "empty"), None)
cache_file = ROOT / "data" / "answer_cache.json"
try:
    entries = len(json.loads(cache_file.read_text(encoding="utf-8") or "{}")) if cache_file.is_file() else 0
    record("Settings", f"Answer cache holds {entries} answers", None)
except ValueError:
    record("Settings", "Answer cache file is unreadable", False, "delete data\\answer_cache.json")

current = None
for group, name, ok, note in rows:
    if group != current:
        print(f"\n{group}")
        current = group
    tag = "INFO" if ok is None else ("PASS" if ok else "FAIL")
    print(f"  {tag}  {name}" + (f"   -> {note}" if note else ""))
passed = sum(1 for row in rows if row[2] is True)
failed = sum(1 for row in rows if row[2] is False)
print(f"\n{passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
