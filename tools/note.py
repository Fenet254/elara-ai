import json
import re
import sys
from pathlib import Path

FOLDER = Path("data/raw/knowledge")


def main():
    if len(sys.argv) < 3:
        sys.exit('usage: python -m tools.note "Title" "What you want Elara to know"')
    title = sys.argv[1].strip()
    body = " ".join(sys.argv[2:]).strip()
    if "..." in body or "\u2026" in body or re.search(r"<[^>]+>", body) or len(body) < 25:
        sys.exit("That looks like placeholder text. Write the real facts as full sentences, with no dots or angle brackets.")
    numbers = [int(match.group(1)) for path in FOLDER.glob("*.md") if (match := re.match(r"(\d+)_", path.name))]
    number = max(numbers + [48]) + 1
    slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_")[:50] or "note"
    summary = re.split(r"(?<=[.!?])\s", body)[0][:200]
    text = (
        "---\n"
        f"title: {json.dumps(title)}\n"
        "category: knowledge\n"
        "status: Reviewed\n"
        f"summary: {json.dumps(summary)}\n"
        "tags:\n  - added\n"
        "---\n\n"
        f"# {title}\n\n{body}\n"
    )
    path = FOLDER / f"{number}_{slug}.md"
    path.write_text(text, encoding="utf-8")
    print("wrote", path)


if __name__ == "__main__":
    main()
