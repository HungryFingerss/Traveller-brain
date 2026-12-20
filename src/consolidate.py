import sys
import time
from collections import Counter

from build_index import write_index
from checks import LINK, bullets, run_consolidation_checks, title
from ingest import ROOT, cut_json, git, load_wiki, read_text, report, show_changes
from llm import MODEL, ask

# Consolidate ONE page: the model tidies it, code checks every line it removed, then it is written and committed.
#   python src/consolidate.py raghu.md --dry-run    shows the new page and the checks, writes nothing
#   python src/consolidate.py people/ravi.md        the same, then writes it, rebuilds the index, commits
#   python src/consolidate.py --all                 every page not done yet, in order; carries on past a failure

TRACES = ROOT / "traces" / "consolidate"
TAG = "before-consolidation"            # B1: tag the wiki before the first page, to compare or go back
LEAVE_ALONE = ("days/", "plans.md", "index.md", "log.md")   # days are the homes of events; plans.md is append-only

TASK = """<task>
Tidy the page {path} (the first page above) following the rules. The other pages are there so you can check
things against them: don't change them.

Reply with only this JSON object, no other text, no code fences:
{"content": "<the full new page>", "removed": [{"line": "<an old line exactly as it was, without its leading '- '>", "reason": "<one of the reasons>"}]}
List EVERY bullet line of the old page that is not on the new page word for word, each with one reason:
  "duplicate of [[<a day page, or Plans>]]"
  "merged into: <the new line exactly, without its leading '- '>"
  "answered by: <the new line exactly, without its leading '- '>"
If the page needs no tidying, return it unchanged with an empty list.
</task>"""


def all_pages(wiki):
    # The order for --all: raghu.md, the trip pages, the people, the places.
    paths = [path.removeprefix("wiki/") for path in wiki]
    return (["raghu.md"] + [p for p in paths if p.startswith("trips/")]
            + [p for p in paths if p.startswith("people/")] + [p for p in paths if p.startswith("places/")])


def done_pages():
    # Pages already consolidated since the tag, from commit messages like "consolidate people/ravi.md".
    subjects = git("log", f"{TAG}..HEAD", "--format=%s").splitlines()
    return {subject.split()[1] for subject in subjects if subject.startswith("consolidate ")}


def linked_pages(content, wiki):
    # {path: content} for every page this page links to, in the order the links first appear.
    by_title = {title(text): path for path, text in wiki.items()}
    found = {}
    for name in LINK.findall(content):
        path = by_title.get(name)
        if path and path not in found:
            found[path] = wiki[path]
    return found


def build_prompt(rules, path, content, linked):
    parts = [f"<rules>\n{rules}\n</rules>", f'<page path="{path}" tidy="this one">\n{content}\n</page>']
    for other, text in linked.items():
        if other != path:
            parts.append(f'<page path="{other}">\n{text}\n</page>')
    parts.append(TASK.replace("{path}", path))
    return "\n\n".join(parts)


def read_reply(reply):
    # '{"content": "...", "removed": [...]}' -> (content, removed). Line endings become \n; the page ends with \n.
    data = cut_json(reply)
    content, removed = data.get("content"), data.get("removed", [])
    if not isinstance(content, str) or not isinstance(removed, list):
        raise RuntimeError('the reply needs "content" (the page) and "removed" (a list)')
    return content.replace("\r\n", "\n").rstrip("\n") + "\n", removed


def numbers(old, new, removed):
    # One line of numbers per page, for the table in findings.md.
    def count(content, start):
        return sum(text.startswith(start) for text in bullets(content))
    kinds = Counter(str(item.get("reason", "")).split(":")[0].split(" [[")[0] for item in removed if isinstance(item, dict))
    return (f"lines {len(bullets(old))} -> {len(bullets(new))}, words {len(old.split())} -> {len(new.split())}, "
            f"open ⚠ {count(old, '⚠ conflict:')} -> {count(new, '⚠ conflict:')}, "
            f"resolved {count(new, 'resolved ') - count(old, 'resolved ')}, "
            f"removed: {', '.join(f'{kind} ×{n}' for kind, n in kinds.items()) or 'none'}")


def consolidate(page, dry_run):
    # One page: read, propose, check, apply. Returns True if every check passed.
    path = "wiki/" + page
    wiki = load_wiki()
    old = wiki[path]
    linked = linked_pages(old, wiki)
    prompt = build_prompt(read_text(ROOT / "CONSOLIDATE.md"), path, old, linked)
    trace_dir = TRACES / page.removesuffix(".md").replace("/", "_") / (
        time.strftime("%Y-%m-%d_%H-%M-%S") + ("_dry" if dry_run else ""))
    trace_dir.mkdir(parents=True)
    (trace_dir / "prompt.md").write_text(prompt, encoding="utf-8")

    print(f"\nconsolidate {page}{' (dry run)' if dry_run else ''}: {len(linked)} linked pages, "
          f"asking {MODEL} ({len(prompt):,} chars) ...", flush=True)
    started = time.time()
    try:
        reply = ask(prompt)
        (trace_dir / "reply.md").write_text(reply, encoding="utf-8")
        new, removed = read_reply(reply)
    except RuntimeError as error:
        print(f"  stopped: {error}  (trace: {trace_dir.relative_to(ROOT)})")
        return False
    print(f"  reply in {time.time() - started:.0f} s")

    results = run_consolidation_checks(path, wiki, new, removed)
    show_changes([{"path": path, "content": new}], wiki)
    text = report(results) + "\n" + numbers(old, new, removed)
    (trace_dir / "checks.txt").write_text(text + "\n", encoding="utf-8")
    print(f"\nchecks:\n{text}\ntrace: {trace_dir.relative_to(ROOT)}")

    if any(results.values()):
        print("some checks failed: nothing written")
        return False
    if dry_run:
        print("dry run: nothing written")
        return True
    (ROOT / path).write_text(new, encoding="utf-8", newline="\n")
    write_index()
    git("add", "--", "wiki")
    message = f"consolidate {page}" + ("" if new != old else " (no change)")
    git("commit", "--allow-empty", "-m", message, "--", "wiki")    # one commit per page, only wiki/
    print(f'commit {git("rev-parse", "--short", "HEAD").strip()} "{message}"')
    return True


def main():
    sys.stdout.reconfigure(encoding="utf-8")         # so ⚠ prints on Windows
    args = sys.argv[1:]
    dry_run = "--dry-run" in args
    pages = [arg.removeprefix("wiki/") for arg in args if arg != "--dry-run"]
    if len(pages) != 1:
        sys.exit("usage: python src/consolidate.py <page, e.g. people/ravi.md> [--dry-run]\n"
                 "       python src/consolidate.py --all [--dry-run]")
    if not git("tag", "--list", TAG).strip():
        sys.exit(f"no tag {TAG} yet: run  git tag {TAG}  first, so you can always compare or go back")
    if not dry_run and git("status", "--porcelain", "--", "wiki"):
        sys.exit("wiki/ has uncommitted changes: commit or discard them first")
    wiki = load_wiki()
    done = done_pages()

    if pages != ["--all"]:
        page = pages[0]
        if page.startswith(LEAVE_ALONE):
            sys.exit(f"{page}: left alone (day pages are the homes of events; plans.md only ever gains lines)")
        if "wiki/" + page not in wiki:
            sys.exit(f"no page wiki/{page}")
        if page in done and not dry_run:
            sys.exit(f"{page} is already consolidated (see git log {TAG}..HEAD)")
        sys.exit(0 if consolidate(page, dry_run) else 1)

    todo = [page for page in all_pages(wiki) if page not in done]
    print(f"{len(todo)} pages to consolidate ({len(done)} already done)")
    started = time.time()
    failed = [page for page in todo if not consolidate(page, dry_run)]
    print(f"\n{len(todo) - len(failed)} of {len(todo)} passed in {(time.time() - started) / 60:.0f} min")
    if failed:
        print("failed (nothing written; run each again on its own):\n  " + "\n  ".join(failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
