import src.netfix
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

import frontmatter
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

USER = os.getenv("GITHUB_USER", "Fenet254")
TOKEN = os.getenv("GITHUB_TOKEN", "")
OUT_DIR = ROOT / "data" / "raw" / "github"
PROCESSED = ROOT / "data" / "processed"
HASH_FILE = ROOT / "data" / "github_sync.hash"
API = "https://api.github.com"
EXCLUDE = re.compile(r"deepobfus|doctransformer|obfuscat|\binsa\b", re.I)
README_LIMIT = 2500


def call(path, raw=False):
    headers = {
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    res = requests.get(f"{API}{path}", headers=headers, timeout=30)
    if res.status_code == 401 and "Authorization" in headers:
        headers.pop("Authorization")
        res = requests.get(f"{API}{path}", headers=headers, timeout=30)
    return res


def list_repos():
    repos = []
    page = 1
    while True:
        res = call(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed&page={page}")
        if res.status_code != 200:
            sys.exit(f"GitHub returned {res.status_code}: {res.json().get('message', '')}")
        batch = res.json()
        repos.extend(batch)
        if len(batch) < 100:
            return repos
        page += 1


def read_readme(name):
    res = call(f"/repos/{USER}/{name}/readme", raw=True)
    return res.text[:README_LIMIT] if res.status_code == 200 else ""


def build_doc(repo, readme, languages):
    description = repo.get("description") or ""
    topics = repo.get("topics") or []
    readme = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", readme)
    readme = re.sub(r"<[^>]+>", "", readme)
    readme = re.sub(r"\n(?=#{1,2} )", "\n---\n", readme).strip()
    facts = [f"Repository: {repo['name']}", f"Link: {repo['html_url']}"]
    if description:
        facts.append(f"Description: {description}")
    if languages:
        facts.append("Languages: " + ", ".join(languages))
    if topics:
        facts.append("Topics: " + ", ".join(topics))
    facts.append(f"Last pushed: {repo['pushed_at'][:10]}")
    body = "\n".join(facts)
    if readme:
        body += "\n---\n" + readme
    meta = {
        "title": repo["name"],
        "category": "projects",
        "tags": ["github"] + languages[:3] + topics[:4],
        "status": "active",
        "url": repo["html_url"],
    }
    return frontmatter.dumps(frontmatter.Post(body, **meta))


def main(force=False, rebuild_index=True):
    if not TOKEN:
        print("No GITHUB_TOKEN in .env, so the limit is 60 requests per hour")
    repos = [r for r in list_repos() if not r["fork"] and r["name"].lower() != USER.lower()]
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    kept = {}
    skipped = []
    for repo in repos:
        name = repo["name"]
        description = repo.get("description") or ""
        topics = repo.get("topics") or []
        if EXCLUDE.search(" ".join([name, description, " ".join(topics)])):
            skipped.append(name)
            continue
        readme = read_readme(name)
        if EXCLUDE.search(readme[:3000]):
            skipped.append(name)
            continue
        if not readme and not description:
            continue
        lang_res = call(f"/repos/{USER}/{name}/languages")
        languages = list(lang_res.json())[:4] if lang_res.status_code == 200 else []
        kept[f"{name}.md"] = build_doc(repo, readme, languages)

    for stale in OUT_DIR.glob("*.md"):
        if stale.name not in kept:
            stale.unlink()
    for filename, content in kept.items():
        (OUT_DIR / filename).write_text(content, encoding="utf-8")

    print(f"Included {len(kept)} repos: " + ", ".join(sorted(n[:-3] for n in kept)))
    print(f"Excluded {len(skipped)} repos by the exclude list" + (": " + ", ".join(skipped) if skipped else ""))

    digest = hashlib.sha256("".join(kept[k] for k in sorted(kept)).encode("utf-8")).hexdigest()
    previous = HASH_FILE.read_text(encoding="utf-8").strip() if HASH_FILE.exists() else ""
    if digest == previous and not force:
        print("No changes since the last sync, index untouched")
        return

    if not rebuild_index:
        HASH_FILE.write_text(digest, encoding="utf-8")
        return

    try:
        if PROCESSED.exists():
            shutil.rmtree(PROCESSED)
    except PermissionError:
        sys.exit("Stop the backend first, then run this again")

    from src.ingestion.ingest import build_index

    build_index()
    HASH_FILE.write_text(digest, encoding="utf-8")


if __name__ == "__main__":
    main(force="--force" in sys.argv)
