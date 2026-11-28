import hashlib
import os
import re
from pathlib import Path

import frontmatter

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
SKIP = ("[TODO", "[DEPLOY_LINK]")
CORE = ("identity/00_identity.md", "knowledge/01_about.md")


def summarize(post, body):
    given = str(post.get("summary", "")).strip()
    if given:
        return given[:200]
    for line in body.splitlines():
        line = line.strip()
        if line and not line.startswith(("#", "---", "|", "```")):
            return line[:200]
    return ""


def load_brain():
    parts = []
    meta = {}
    docs = {}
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
        docs[key] = {"title": title, "body": body, "summary": summarize(post, body)}
        parts.append(f"### SOURCE {key} | {title}\n{body}")
    return "\n\n".join(parts), meta, docs


BRAIN, META, DOCS = load_brain()
BRAIN_TOKENS = len(BRAIN) // 4
_index = None


def version():
    return hashlib.sha1(BRAIN.encode("utf-8")).hexdigest()[:10]


def refresh_brain():
    global BRAIN, BRAIN_TOKENS, _index
    text, meta, docs = load_brain()
    BRAIN = text
    BRAIN_TOKENS = len(text) // 4
    META.clear()
    META.update(meta)
    DOCS.clear()
    DOCS.update(docs)
    _index = None


def knowledge_mode():
    mode = os.getenv("KNOWLEDGE_MODE", "auto").lower()
    if mode in ("full", "routed", "retrieve"):
        return mode
    return "full" if BRAIN_TOKENS <= int(os.getenv("BRAIN_TOKEN_LIMIT", "60000")) else "routed"


def use_full_brain():
    return knowledge_mode() == "full"


def tokens(text):
    return re.findall(r"[a-z0-9]+", text.lower())


def catalog():
    return "\n".join(f"{key} | {doc['title']} | {doc['summary']}" for key, doc in DOCS.items())


def rank_docs(query, top=8):
    global _index
    from rank_bm25 import BM25Okapi

    keys = list(DOCS)
    if not keys:
        return []
    if _index is None or _index[0] != keys:
        corpus = [tokens(f"{DOCS[k]['title']} {DOCS[k]['summary']} {DOCS[k]['body']}") for k in keys]
        _index = (keys, BM25Okapi(corpus))
    scores = _index[1].get_scores(tokens(query))
    order = sorted(range(len(keys)), key=lambda i: scores[i], reverse=True)[:top]
    return [keys[i] for i in order if scores[i] > 0]


def compose(keys, budget=70000):
    chosen = []
    for key in list(CORE) + list(keys):
        if key in DOCS and key not in chosen:
            chosen.append(key)
    parts = []
    used = 0
    for key in chosen:
        doc = DOCS[key]
        block = f"### SOURCE {key} | {doc['title']}\n{doc['body'][:14000]}"
        if used + len(block) > budget:
            break
        parts.append(block)
        used += len(block)
    return "\n\n".join(parts)
