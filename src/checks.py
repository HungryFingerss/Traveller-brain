import re
import sys

# Code checks on the model's proposal: "the model proposes, code decides".
# Every check returns a list of problems; an empty list means it passed.
# Nothing here reads or writes files: ingest.py passes the pages in, which also makes the self-test below easy.
#
#   changes   = the proposal: [{"path": "wiki/...", "content": "<full page>"}, ...]
#   old_pages = every page on disk before this ingest: {"wiki/people/x.md": "<content>", ...}
#   shown     = the paths the model was shown in its prompt

BULLET = re.compile(r"^\s*[-*+] (.*)$")      # a bullet line at any indent; group 1 = its text
SOURCE = re.compile(                         # one of the three source shapes, at the very end of the line
    r"\((stated by Raghu|said by .+|inferred: .+), \d{4}-\d{2}-\d{2}; "
    r"raw/\d{4}-\d{2}-\d{2}\.md(, raw/\d{4}-\d{2}-\d{2}\.md)*\)$"
)
LINK = re.compile(r"\[\[(.+?)\]\]")
NO_FACT_PAGES = ("wiki/index.md", "wiki/log.md")    # their bullets are not facts


def bullets(content):
    # The text of every bullet line, without the "- " and without trailing spaces.
    found = []
    for line in content.splitlines():
        match = BULLET.match(line)
        if match:
            found.append(match.group(1).rstrip())
    return found


def title(content):
    # The page title: the first "# " line.
    for line in content.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None


def check_paths(changes):
    # (a) every path is a .md file inside wiki/, and no path is listed twice.
    problems = []
    seen = set()
    for change in changes:
        path = change["path"]
        if not path.startswith("wiki/") or ".." in path.split("/") or "\\" in path or not path.endswith(".md"):
            problems.append(f"{path}: not a .md file inside wiki/")
        if path == "wiki/index.md":
            problems.append(f"{path}: built by code after every update; don't write it")
        if path in seen:
            problems.append(f"{path}: listed twice")
        seen.add(path)
    return problems


def check_sources(changes):
    # (b) every bullet line ends with one of the three source shapes.
    problems = []
    for change in changes:
        if change["path"] in NO_FACT_PAGES:
            continue
        for text in bullets(change["content"]):
            if not SOURCE.search(text):
                problems.append(f"{change['path']}: no source: - {text}")
    return problems


def check_links(changes, old_pages):
    # (c) every [[link]] matches the title of a page that exists or is created in this update.
    final = dict(old_pages)
    for change in changes:
        final[change["path"]] = change["content"]
    titles = {title(content) for content in final.values()}

    problems = []
    for change in changes:
        for name in sorted(set(LINK.findall(change["content"]))):
            if name not in titles:
                problems.append(f"{change['path']}: [[{name}]] has no page")
    return problems


def check_no_silent_deletion(changes, old_pages):
    # (d) every bullet of an old page is still there word for word, or kept after "before: " (a correction).
    # index.md is skipped: its lines are meant to be rewritten. log.md is checked, so it stays append-only.
    problems = []
    for change in changes:
        path = change["path"]
        if path not in old_pages or path == "wiki/index.md":
            continue
        new_lines = bullets(change["content"])
        befores = [text.split("before: ", 1)[1] for text in new_lines if "before: " in text]
        for text in bullets(old_pages[path]):
            if text not in new_lines and text not in befores:
                problems.append(f"{path}: dropped: - {text}")
    return problems


def check_log(changes, old_pages, date):
    # (e) log.md gained exactly one line, and it mentions today's raw file.
    new_log = None
    for change in changes:
        if change["path"] == "wiki/log.md":
            new_log = change["content"]
    if new_log is None:
        return ["wiki/log.md: not in the changes"]

    old_lines = bullets(old_pages.get("wiki/log.md", ""))
    added = [text for text in bullets(new_log) if text not in old_lines]
    if len(added) != 1:
        return [f"wiki/log.md: expected 1 new line, got {len(added)}"]
    if f"raw/{date}.md" not in added[0]:
        return [f"wiki/log.md: the new line doesn't mention raw/{date}.md"]
    return []


def check_shown(changes, old_pages, shown):
    # (f) an existing page may only be changed if the model was shown it (otherwise it must ask first).
    problems = []
    for change in changes:
        if change["path"] in old_pages and change["path"] not in shown:
            problems.append(f"{change['path']}: changed without being shown (the model should ask for it)")
    return problems


def run_checks(changes, old_pages, shown, date):
    # Every check, in order. Returns {check name: [problems]}; all lists empty = passed.
    return {
        "(a) paths inside wiki/": check_paths(changes),
        "(b) every fact has a source": check_sources(changes),
        "(c) every link has a page": check_links(changes, old_pages),
        "(d) no silent deletion": check_no_silent_deletion(changes, old_pages),
        "(e) log.md gained a line": check_log(changes, old_pages, date),
        "(f) only edit pages shown": check_shown(changes, old_pages, shown),
    }


if __name__ == "__main__":
    # Self-test with a made-up wiki: python src/checks.py
    # Two good proposals, then one bad proposal per check. Each bad one should be caught by exactly its check.
    sys.stdout.reconfigure(encoding="utf-8")

    person = "wiki/people/example-person.md"
    fort = "wiki/places/example-fort.md"
    log = "wiki/log.md"
    cafe_line = "- Runs a cafe. (stated by Raghu, 2025-03-03; raw/2025-03-03.md)\n"
    old = {
        "wiki/index.md": "# Index\n",
        log: "# Log\n- 2025-03-03 | raw/2025-03-03.md | new: people/example-person.md | updated: index.md\n",
        person: "# Example Person\n\nType: person\n\n## Facts\n" + cafe_line,
        fort: "# Example Fort\n\nType: place\n\n## Facts\n- Old fort on a hill. (stated by Raghu, 2025-03-03; raw/2025-03-03.md)\n",
    }
    shown = {"wiki/index.md", log, person}          # the fort page was NOT shown
    date = "2025-03-04"
    src = "(stated by Raghu, 2025-03-04; raw/2025-03-04.md)"
    new_fact = f"- Has a sister. {src}\n"
    new_log = old[log] + "- 2025-03-04 | raw/2025-03-04.md | new: none | updated: people/example-person.md\n"
    corrected = old[person].replace(
        cafe_line,
        f"- Runs a bakery. {src}\n  - corrected 2025-03-04, before: {cafe_line[2:]}",
    )

    def proposal(person_page, log_page=new_log, extra=()):
        return [{"path": person, "content": person_page}, {"path": log, "content": log_page}, *extra]

    cases = {
        "good: adds a fact": proposal(old[person] + new_fact),
        "good: a proper correction": proposal(corrected),
        "bad: path outside wiki/": proposal(old[person] + new_fact, extra=[{"path": "raw/2025-03-04.md", "content": "x\n"}]),
        "bad: writes index.md": proposal(old[person] + new_fact, extra=[{"path": "wiki/index.md", "content": "# Index\n"}]),
        "bad: fact with no source": proposal(old[person] + "- Has a sister.\n"),
        "bad: link to a missing page": proposal(old[person] + f"- Sister of [[Other Person]]. {src}\n"),
        "bad: fact quietly dropped": proposal(old[person].replace(cafe_line, "") + new_fact),
        "bad: no new log line": proposal(old[person] + new_fact, log_page=old[log]),
        "bad: edits a page not shown": proposal(old[person] + new_fact, extra=[{"path": fort, "content": old[fort] + f"- Closed on Mondays. {src}\n"}]),
    }
    for name, changes in cases.items():
        results = run_checks(changes, old, shown, date)
        failed = [check for check, problems in results.items() if problems]
        print(f"{name:<30} -> {', '.join(failed) or 'all passed'}")
