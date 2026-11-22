import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

USER = os.getenv("GITHUB_USER", "Fenet254")
TOKEN = os.getenv("GITHUB_TOKEN", "")
API = "https://api.github.com"
EXCLUDE = re.compile(r"deepobfus|doctransformer|obfuscat|\binsa\b", re.I)

mcp = FastMCP("fenet-github")


def get(path, raw=False):
    headers = {
        "Accept": "application/vnd.github.raw+json" if raw else "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    res = requests.get(f"{API}{path}", headers=headers, timeout=20)
    if res.status_code == 401 and "Authorization" in headers:
        headers.pop("Authorization")
        res = requests.get(f"{API}{path}", headers=headers, timeout=20)
    res.raise_for_status()
    return res


def visible_repos():
    repos = []
    page = 1
    while True:
        batch = get(f"/users/{USER}/repos?per_page=100&type=owner&sort=pushed&page={page}").json()
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return [
        repo for repo in repos
        if not repo["fork"]
        and repo["name"].lower() != USER.lower()
        and not EXCLUDE.search(" ".join([repo["name"], repo.get("description") or "", " ".join(repo.get("topics") or [])]))
    ]


def brief(repo):
    return {
        "name": repo["name"],
        "description": repo.get("description"),
        "language": repo.get("language"),
        "pushed": repo["pushed_at"][:10],
        "url": repo["html_url"],
    }


@mcp.tool()
def repo_count() -> str:
    """Number of public GitHub repositories Fenet has, forks and hidden ones excluded."""
    return json.dumps({"owner": USER, "public_repositories": len(visible_repos())})


@mcp.tool()
def list_repos(limit: int = 8) -> str:
    """Fenet's public repositories, most recently updated first."""
    repos = visible_repos()[: max(1, min(limit, 20))]
    return json.dumps({"repositories": [brief(repo) for repo in repos]}, ensure_ascii=False)


@mcp.tool()
def get_repo(name: str) -> str:
    """Details of one public repository: description, languages, topics and a README excerpt."""
    match = next((repo for repo in visible_repos() if repo["name"].lower() == name.lower().strip()), None)
    if match is None:
        return json.dumps({"error": f"No public repository named {name}"})
    languages = list(get(f"/repos/{USER}/{match['name']}/languages").json())[:5]
    try:
        readme = get(f"/repos/{USER}/{match['name']}/readme", raw=True).text
    except requests.HTTPError:
        readme = ""
    if EXCLUDE.search(readme[:3000]):
        return json.dumps({"error": f"No public repository named {name}"})
    readme = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", readme)[:1500]
    return json.dumps(
        {**brief(match), "languages": languages, "topics": match.get("topics") or [], "readme_excerpt": readme},
        ensure_ascii=False,
    )


@mcp.tool()
def recent_activity(limit: int = 5) -> str:
    """Fenet's latest public GitHub events: pushes and new repositories."""
    allowed = {repo["name"] for repo in visible_repos()}
    events = []
    seen = set()
    for event in get(f"/users/{USER}/events/public?per_page=50").json():
        name = event["repo"]["name"].split("/")[-1]
        if event["type"] not in ("PushEvent", "CreateEvent") or name not in allowed:
            continue
        if event["type"] == "CreateEvent" and event["payload"].get("ref_type") != "repository":
            continue
        kind = "new repository" if event["type"] == "CreateEvent" else "push"
        key = (kind, name, event["created_at"][:10])
        if key in seen:
            continue
        seen.add(key)
        events.append({"type": kind, "repo": name, "date": key[2], "url": f"https://github.com/{USER}/{name}"})
    return json.dumps({"events": events[: max(1, min(limit, 10))]})


if __name__ == "__main__":
    mcp.run(transport="stdio")
