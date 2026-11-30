import json
import os
import time
from pathlib import Path

from src.generation import brain

PATH = Path(__file__).resolve().parents[2] / "data" / "answer_cache.json"
SEED = PATH.with_name("answer_cache_seed.json")
TTL = 24 * 3600
_store = {}
_loaded = False


def enabled():
    return os.getenv("ANSWER_CACHE", "0") == "1"


def _load():
    global _store, _loaded
    if _loaded:
        return
    _loaded = True
    for source in (PATH, SEED):
        if source.is_file():
            try:
                _store = json.loads(source.read_text(encoding="utf-8"))
            except ValueError:
                continue
            if source == SEED:
                for item in _store.values():
                    item["at"] = time.time()
            break


def _key(query, mode):
    knowledge = os.getenv("KNOWLEDGE_MODE", "auto")
    return f"{brain.version()}|{knowledge}|{mode}|" + " ".join(query.lower().split())


def get(query, mode):
    _load()
    item = _store.get(_key(query, mode))
    if item and time.time() - item["at"] < TTL:
        return item
    return None


def put(query, mode, reply, sources, topic, options):
    _load()
    _store[_key(query, mode)] = {"at": time.time(), "reply": reply, "sources": sources, "topic": topic, "options": options}
    try:
        PATH.parent.mkdir(parents=True, exist_ok=True)
        PATH.write_text(json.dumps(_store, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
