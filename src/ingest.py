import difflib
import json
import re
import subprocess
import sys
import time
from pathlib import Path

from build_index import write_index
from checks import run_checks
from llm import MODEL, ask

# Ingest ONE journal day into the wiki: read, find, propose, check, apply, commit.
#   python src/ingest.py 2026-10-01 --dry-run    shows the proposal and the checks, writes nothing
#   python src/ingest.py 2026-10-01              the same, then writes the pages and commits

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
RAW = ROOT / "raw"
TRACES = ROOT / "traces"
ALWAYS = ["wiki/log.md", "wiki/plans.md", "wiki/raghu.md"]    # loaded every time, if they exist
MAX_ASKS = 2                                                  # how many times the model may ask for pages

INDEX_LINE = re.compile(r"^- \[\[(.+?)\]\] \((.+?\.md)\)")    # - [[Title]] (people/title.md): ...

TASK = """<task>
The journal above is raw/{date}.md, the next day of Raghu's journal. Update the wiki so it holds everything this
day adds, following the rules exactly.

You were shown the index and the pages above. Every other page exists, but you only know its index line.
- If you need an existing page you were not shown (to change it, or to check something on it), ask for it first.
  Reply with only: {"need": ["wiki/people/example-person.md"]}
- Otherwise reply with only:
  {"changes": [{"path": "wiki/...", "content": "<the full new page>"}]}
  List every page you create or change, each with its full content, including wiki/log.md.
  Leave out pages that don't change. Never include wiki/index.md: code rebuilds it after your update.

Reply with the JSON object only: no other text, no code fences.
</task>"""


# ---------- small helpers ----------

def read_text(path):
    return path.read_text(encoding="utf-8")


def load_wiki():
    # Every page on disk, keyed by its path from the project root: {"wiki/people/ravi.md": "<content>"}
    pages = {}
    for file in sorted(WIKI.rglob("*.md")):
        pages[file.relative_to(ROOT).as_posix()] = read_text(file)
    return pages


def git(*args):
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def cut_json(reply):
    # The JSON object: from the first { to the last }. Anything around it is ignored.
    start = reply.find("{")
    end = reply.rfind("}")
    if start == -1 or end == -1:
        raise RuntimeError("no JSON in the reply")
    try:
        return json.loads(reply[start:end + 1])
    except json.JSONDecodeError as error:
        raise RuntimeError(f"the JSON did not parse: {error}")


# ---------- FIND ----------

def index_names(index_text):
    # {path: [title, other names...]} from index lines like
    # - [[Example Person]] (people/example-person.md): runs [[Example Cafe]]. Also called: EP, the cafe owner
    names = {}
    for line in index_text.splitlines():
        match = INDEX_LINE.match(line.strip())
        if not match:
            continue
        found = [match.group(1)]
        if "Also called:" in line:
            others = line.split("Also called:", 1)[1].split(",")
            found += [name.strip(" .") for name in others if name.strip(" .")]
        names["wiki/" + match.group(2)] = found
    return names


def find_pages(raw_text, index_text, wiki):
    # Code, not the model: which pages does this day touch? {path: why it was loaded}
    found = {}
    for path, names in index_names(index_text).items():
        for name in names:
            # the whole name, any upper/lower case, not inside a longer word ("Ravi" doesn't match "Ravindra")
            if re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", raw_text, re.IGNORECASE):
                found[path] = f'matched "{name}"'
                break
    for path in ALWAYS:
        if path not in found:
            found[path] = "always loaded"
    return {path: why for path, why in found.items() if path in wiki}     # only pages that really exist


# ---------- PROPOSE ----------

def build_prompt(brain, index_text, pages, date, raw_text):
    # Rules first (the same every time, so it can be cached), then the index, the pages, the new day, the task.
    parts = [f"<rules>\n{brain}\n</rules>", f"<index>\n{index_text}\n</index>"]
    for path, content in pages.items():
        parts.append(f'<page path="{path}">\n{content}\n</page>')
    parts.append(f'<journal path="raw/{date}.md">\n{raw_text}\n</journal>')
    parts.append(TASK.replace("{date}", date))
    return "\n\n".join(parts)


def clean_changes(changes):
    # The proposal must be a list of {"path": str, "content": str}. Line endings become \n; pages end with \n.
    if not isinstance(changes, list):
        raise RuntimeError('"changes" is not a list')
    cleaned = []
    for change in changes:
        if not isinstance(change, dict) or not isinstance(change.get("path"), str) or not isinstance(change.get("content"), str):
            raise RuntimeError(f"a change is not {{path, content}}: {str(change)[:200]}")
        content = change["content"].replace("\r\n", "\n").rstrip("\n") + "\n"
        cleaned.append({"path": change["path"].strip(), "content": content})
    return cleaned


def propose(brain, index_text, pages, date, raw_text, wiki, trace_dir):
    # Ask the model. If it asks for pages, load them and ask again (at most MAX_ASKS times).
    # Returns (changes, pages), where pages = everything the model was finally shown.
    for round_no in range(1, MAX_ASKS + 2):
        prompt = build_prompt(brain, index_text, pages, date, raw_text)
        (trace_dir / f"round{round_no}_prompt.md").write_text(prompt, encoding="utf-8")

        print(f"round {round_no}: asking {MODEL} ({len(prompt):,} chars) ...", flush=True)
        started = time.time()
        reply = ask(prompt)
        (trace_dir / f"round{round_no}_reply.md").write_text(reply, encoding="utf-8")
        print(f"  reply in {time.time() - started:.0f} s")

        data = cut_json(reply)
        if "changes" in data:
            return clean_changes(data["changes"]), pages

        if "need" in data:
            if round_no > MAX_ASKS:
                raise RuntimeError(f"the model asked for pages again after {MAX_ASKS} asks")
            asked = [path if path.startswith("wiki/") else "wiki/" + path for path in data["need"]]
            print(f"  model asked for: {', '.join(asked)}")
            bad = [path for path in asked if path not in wiki or path in pages]
            if bad:
                raise RuntimeError(f"asked for pages that don't exist or were already shown: {', '.join(bad)}")
            for path in asked:
                pages[path] = wiki[path]
            continue

        raise RuntimeError('the reply has neither "changes" nor "need"')


# ---------- CHECK and show ----------

def show_changes(changes, wiki):
    # New pages in full; changed pages as a diff (- removed line, + added line).
    for change in changes:
        path, content = change["path"], change["content"]
        if path not in wiki:
            print(f"\n=== {path} (new)\n{content}", end="")
        else:
            print(f"\n=== {path} (changed)")
            diff = difflib.unified_diff(wiki[path].splitlines(), content.splitlines(), lineterm="", n=1)
            for line in list(diff)[2:]:          # skip the two "---/+++" header lines
                print(line)


def report(results):
    lines = []
    for check, problems in results.items():
        lines.append(f"{'ok  ' if not problems else 'FAIL'} {check}")
        for problem in problems:
            lines.append(f"       {problem}")
    return "\n".join(lines)


# ---------- APPLY ----------

def apply(changes, date):
    for change in changes:
        file = ROOT / change["path"]
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(change["content"], encoding="utf-8", newline="\n")
    write_index()                                            # code, not the model, keeps the index
    git("add", "--", "wiki")
    git("commit", "-m", f"ingest {date}", "--", "wiki")     # commits only wiki/, nothing else you staged
    return git("rev-parse", "--short", "HEAD").strip()


def main():
    sys.stdout.reconfigure(encoding="utf-8")     # so ⚠ and other symbols print on Windows

    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    dates = [arg for arg in args if arg != "--dry-run"]
    if len(dates) != 1 or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dates[0]):
        sys.exit("usage: python src/ingest.py YYYY-MM-DD [--dry-run]")
    date = dates[0]
    raw_file = RAW / f"{date}.md"
    if not raw_file.exists():
        sys.exit(f"no journal file raw/{date}.md")

    # READ
    brain = read_text(ROOT / "BRAIN.md")
    wiki = load_wiki()
    index_text = wiki["wiki/index.md"]
    raw_text = read_text(raw_file)
    if f"raw/{date}.md" in wiki.get("wiki/log.md", ""):
        sys.exit(f"raw/{date}.md is already in wiki/log.md: this day was ingested before")
    if not dry_run and git("status", "--porcelain", "--", "wiki"):
        sys.exit("wiki/ has uncommitted changes: commit or discard them first")

    # FIND
    found = find_pages(raw_text, index_text, wiki)
    print(f"ingest {date}{' (dry run)' if dry_run else ''}")
    print("found pages:" if found else "found pages: none")
    for path, why in found.items():
        print(f"  {path}  ({why})")
    pages = {path: wiki[path] for path in found}

    # PROPOSE
    trace_dir = TRACES / date / (time.strftime("%H-%M-%S") + ("_dry" if dry_run else ""))
    trace_dir.mkdir(parents=True)
    try:
        changes, pages = propose(brain, index_text, pages, date, raw_text, wiki, trace_dir)
    except RuntimeError as error:
        sys.exit(f"stopped: {error}\n(the prompt and reply are in {trace_dir.relative_to(ROOT)})")

    # CHECK
    shown = set(pages) | {"wiki/index.md"}
    results = run_checks(changes, wiki, shown, date)
    show_changes(changes, wiki)
    text = report(results)
    (trace_dir / "checks.txt").write_text(text + "\n", encoding="utf-8")
    print(f"\nchecks:\n{text}")
    print(f"trace: {trace_dir.relative_to(ROOT)}")

    if any(results.values()):
        sys.exit("\nsome checks failed: nothing written")
    if dry_run:
        print("\ndry run: nothing written")
        return

    # APPLY
    commit = apply(changes, date)
    print(f"\nwrote {len(changes)} pages, commit {commit} \"ingest {date}\"")


if __name__ == "__main__":
    main()
