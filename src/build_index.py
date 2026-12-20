import sys
from pathlib import Path

from checks import bullets, title

# Mini plan 5, part A: wiki/index.md is built by code from the pages, so it can't drift or invent.
#   python src/build_index.py
# ingest.py and consolidate.py call write_index() after every change.
#
# One line per page: link, path, counts that code can make, and the other names. "Also called:" always goes last,
# because ingest's FIND takes everything after it and splits it on commas.
#   - [[Sunflower Cafe]] (places/sunflower-cafe.md): Visits: 4. ⚠ 1. Linked from: 14.
#   - [[Ravi]] (people/ravi.md): Linked from: 21. Also called: Ravikumar, R

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
SKIP = ("index.md", "log.md")
SECTIONS = [("People", "people/"), ("Places", "places/"), ("Days", "days/"), ("Trips", "trips/")]   # the rest: Other


def load_pages():
    # {path: content} for every page, with paths relative to wiki/: {"people/ravi.md": "# Ravi\n..."}
    pages = {}
    for file in sorted(WIKI.rglob("*.md")):
        path = file.relative_to(WIKI).as_posix()
        if path not in SKIP:
            pages[path] = file.read_text(encoding="utf-8")
    return pages


def visits(content):
    # How many top-level lines sit under the "## Visits" heading (up to the next "## " heading).
    count, inside = 0, False
    for line in content.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Visits"
        elif inside and line.startswith("- "):
            count += 1
    return count


def also_called(content):
    for line in content.splitlines():
        if line.startswith("Also called:"):
            return line[len("Also called:"):].strip()
    return ""


def index_line(path, pages):
    content = pages[path]
    link = f"[[{title(content) or Path(path).stem}]]"
    parts = []
    if path.startswith("places/"):
        parts.append(f"Visits: {visits(content)}.")          # 0 too: a place he planned but never went to
    conflicts = sum(text.startswith("⚠ conflict:") for text in bullets(content))
    if conflicts:
        parts.append(f"⚠ {conflicts}.")
    linked = sum(link in other for other_path, other in pages.items() if other_path != path)
    parts.append(f"Linked from: {linked}.")
    line = f"- {link} ({path}): {' '.join(parts)}"
    if also_called(content):
        line += f" Also called: {also_called(content)}"
    return line


def build_index():
    pages = load_pages()
    lines = ["# Index"]
    used = set()
    for heading, folder in SECTIONS:
        chosen = [path for path in pages if path.startswith(folder)]
        used.update(chosen)
        lines += ["", f"## {heading}"] + [index_line(path, pages) for path in chosen]
    lines += ["", "## Other"] + [index_line(path, pages) for path in pages if path not in used]
    return "\n".join(lines) + "\n"


def write_index():
    text = build_index()
    (WIKI / "index.md").write_text(text, encoding="utf-8", newline="\n")
    return text


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    print(write_index(), end="")
