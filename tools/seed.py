import json
import sys
from pathlib import Path

from src.generation.intel import COMMON

source = Path("data/answer_cache.json")
stored = json.loads(source.read_text(encoding="utf-8")) if source.is_file() else {}
keep = {key: value for key, value in stored.items() if key.split("|", 3)[-1] in COMMON}
if not keep:
    sys.exit("No common answers in the cache, so the seed was not changed. Run python -m src.generation.warm first.")
Path("data/answer_cache_seed.json").write_text(json.dumps(keep, ensure_ascii=False), encoding="utf-8")
print(len(keep), "common answers in data/answer_cache_seed.json")
