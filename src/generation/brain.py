import os
from pathlib import Path

import frontmatter

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SKIP = ("[TODO", "[DEPLOY_LINK]")


def load_brain():
    parts = []
    meta = {}
    for path in sorted(RAW.rglob("*.md")):
        post = frontmatter.load(path)
        lines = [line for line in post.content.splitlines() if not any(mark in line for mark in SKIP)]
        body = "\n".join(lines).strip()
        if not body:
            continue
        key = path.relative_to(RAW).as_posix()
        title = str(post.get("title", path.stem))
        tags = post.get("tags", [])
        meta[key] = {
            "title": title,
            "category": str(post.get("category", "general")),
            "tags": ",".join(tags) if isinstance(tags, list) else str(tags),
            "status": str(post.get("status", "")),
        }
        parts.append(f"### SOURCE {key} | {title}\n{body}")
    return "\n\n".join(parts), meta


BRAIN, META = load_brain()
BRAIN_TOKENS = len(BRAIN) // 4


def use_full_brain():
    mode = os.getenv("KNOWLEDGE_MODE", "auto").lower()
    if mode == "full":
        return True
    if mode == "retrieve":
        return False
    return BRAIN_TOKENS <= int(os.getenv("BRAIN_TOKEN_LIMIT", "60000"))
