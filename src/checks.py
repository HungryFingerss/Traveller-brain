import re
import sys
from collections import Counter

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


# ---------- consolidation (mini plan 5) ----------
# consolidate.py tidies ONE page. The model returns the new page and every line it removed, each with a reason.
# Code works out for itself which lines are gone, and checks each one, so nothing is lost or invented.
#   path      = "wiki/people/ravi.md", the page being tidied (old_pages[path] is its old version)
#   new       = the new content of that page
#   removed   = [{"line": "<old line>", "reason": "duplicate of [[2026-10-06]]" | "merged into: <new line>"
#                 | "answered by: <new line>"}]

RAW_FILE = re.compile(r"raw/\d{4}-\d{2}-\d{2}\.md")
SOURCE_DATE = re.compile(r", (\d{4}-\d{2}-\d{2}); raw/")


def outline(content):
    # Every bullet with the bullet it sits under: [(text, parent text or None)]
    rows, stack = [], []                 # stack: the bullets above this one, as (indent, text)
    for line in content.splitlines():
        match = BULLET.match(line)
        if not match:
            continue
        indent = len(line) - len(line.lstrip())
        while stack and stack[-1][0] >= indent:
            stack.pop()
        text = match.group(1).rstrip()
        rows.append((text, stack[-1][1] if stack else None))
        stack.append((indent, text))
    return rows


def visit_lines(content):
    # The top-level bullets under the "## Visits" heading.
    found, inside = [], False
    for line in content.splitlines():
        if line.startswith("## "):
            inside = line.strip() == "## Visits"
        elif inside and line.startswith("- "):
            found.append(line[2:].rstrip())
    return found


def source_of(text):
    match = SOURCE.search(text)
    return match.group(0) if match else ""


def date_of(text):
    # The date in a line's source: the day Raghu learned it. Dates as YYYY-MM-DD compare correctly as text.
    match = SOURCE_DATE.search(source_of(text))
    return match.group(1) if match else ""


def is_correction(text):
    return text.startswith("corrected ") and "before: " in text


def is_not_known(text):
    # A ⚠ line saying something isn't known yet, or a correction whose before was one. (A ⚠ conflict is not one.)
    if is_correction(text):
        text = text.split("before: ", 1)[1]
    return text.startswith("⚠") and not text.startswith("⚠ conflict:")


def carries(line, text, leave_out):
    # Does `line` keep the raw files and the links of the removed line `text`? Links in leave_out don't count.
    raws = RAW_FILE.findall(source_of(text))
    links = set(LINK.findall(text)) - leave_out
    return all(raw in source_of(line) for raw in raws) and links <= set(LINK.findall(line))


def gone_lines(old, new):
    # Old bullets that are not on the new page word for word, and not kept after "before: " either.
    # Counted, so dropping one of two identical lines counts too.
    left = Counter(bullets(new))
    for text in bullets(new):
        if "before: " in text:
            left[text.split("before: ", 1)[1]] += 1
    gone = []
    for text in bullets(old):
        if left[text] > 0:
            left[text] -= 1
        else:
            gone.append(text)
    return gone


def reasons(removed):
    # {old line: reason} from the model's list, forgiving a leading "- ".
    found = {}
    for item in removed:
        if isinstance(item, dict):
            line = str(item.get("line", "")).strip().removeprefix("- ").strip()
            found[line] = str(item.get("reason", "")).strip()
    return found


def answered_problem(text, reason, new):
    # "answered by: <line>" is only for a not-known line, and the answer must be on the new page and newer.
    answer = reason[len("answered by:"):].strip().removeprefix("- ").strip()
    if not is_not_known(text):
        return '"answered by" is only for a ⚠ line saying something wasn\'t known'
    if answer not in bullets(new):
        return f'the answer isn\'t on the new page ("{answer[:60]}")'
    if date_of(answer) <= date_of(text):
        return "the answer isn't newer than the ⚠ line"
    return None


def check_removals(path, old_pages, new, removed):
    # (g) no evidence lost: every removed line is listed with a reason, and code can see where its evidence went.
    # Corrections and conflicts are left to (i) and (j).
    this = title(old_pages[path])
    by_title = {title(content): p for p, content in old_pages.items()}
    why = reasons(removed)
    problems = []
    for text in gone_lines(old_pages[path], new):
        if is_correction(text) or text.startswith("⚠ conflict:"):
            continue
        reason = why.get(text)
        problem = None
        duplicate = re.fullmatch(r"duplicate of \[\[(.+?)\]\]", reason or "")
        if reason is None:
            problem = "removed with no reason"
        elif duplicate:
            target = by_title.get(duplicate.group(1), "")
            if not (target.startswith("wiki/days/") or target == "wiki/plans.md"):
                problem = f'"{reason}": only a day page or [[Plans]] can hold a duplicate'
            elif not any(carries(line, text, {this, duplicate.group(1)}) for line in bullets(old_pages[target])):
                problem = f"[[{duplicate.group(1)}]] has no line with its raw file and links"
        elif reason.startswith("merged into:"):
            into = reason[len("merged into:"):].strip().removeprefix("- ").strip()
            if into not in bullets(new):
                problem = f'merged into a line that isn\'t on the new page ("{into[:60]}")'
            elif not carries(into, text, {this}):
                problem = "the merged line doesn't keep its raw file and links"
        elif reason.startswith("answered by:"):
            problem = answered_problem(text, reason, new)
        else:
            problem = f'reason not understood ("{reason}")'
        if problem:
            problems.append(f"{problem}: - {text}")
    return problems


def check_new_facts(new, old_pages):
    # (h) no new facts: every source on the new page is already on some page. The one exception is a pattern:
    # a new "inferred:" source with 2+ evidence lines under it, from 2+ raw files, citing only their raw files.
    known = {source_of(text) for p, content in old_pages.items() if p not in NO_FACT_PAGES for text in bullets(content)}
    rows = outline(new)
    problems = []
    for text, _ in rows:
        source = source_of(text)
        if not source or source in known:
            continue                     # a line with no source at all is (b)'s problem
        evidence = [child for child, parent in rows if parent == text and child.startswith("evidence: ")]
        evidence_raws = {raw for child in evidence for raw in RAW_FILE.findall(source_of(child))}
        if not source.startswith("(inferred: "):
            problems.append(f"new source: - {text}")
        elif len(evidence) < 2 or len(evidence_raws) < 2:
            problems.append(f"a pattern needs 2+ evidence lines from 2+ raw files under it: - {text}")
        elif not set(RAW_FILE.findall(source)) <= evidence_raws:
            problems.append(f"the pattern cites a raw file none of its evidence lines has: - {text}")
    return problems


def check_history(old, new, removed):
    # (i) corrections stay. The one exception: a correction whose before was only "⚠ not known yet",
    # listed as "answered by: <line>". Nothing was ever wrong there.
    why = reasons(removed)
    problems = []
    for text in gone_lines(old, new):
        if not is_correction(text):
            continue
        reason = why.get(text, "")
        if not reason.startswith("answered by:"):
            problems.append(f"correction removed: - {text}")
        elif answered_problem(text, reason, new):
            problems.append(f"{answered_problem(text, reason, new)}: - {text}")
    return problems


def check_conflicts(old, new):
    # (j) a conflict closes only with a resolved line: every old ⚠ conflict line is still there, or is kept word for
    # word as "before: ⚠ conflict: ..." under a "resolved <date>: ..." line whose source is newer than the conflict's.
    rows = outline(new)
    was_open = Counter(text for text in bullets(old) if text.startswith("⚠ conflict:"))
    still_open = Counter(text for text, _ in rows if text.startswith("⚠ conflict:"))
    closed = Counter()
    problems = []
    for text, parent in rows:
        if text.startswith("before: "):
            claim = text[len("before: "):]
            if not claim.startswith("⚠ conflict:") or not (parent or "").startswith("resolved "):
                problems.append(f'a "before:" line must be a ⚠ conflict under a "resolved" line: - {text}')
            elif date_of(parent) <= date_of(claim):
                problems.append(f"resolved by evidence that isn't newer than the conflict: - {parent}")
            else:
                closed[claim] += 1
        if text.startswith("resolved ") and not any(up == text and child.startswith("before: ⚠ conflict:")
                                                    for child, up in rows):
            problems.append(f"a resolved line with no ⚠ conflict under it: - {text}")
    for claim in set(was_open) | set(still_open) | set(closed):
        if still_open[claim] + closed[claim] < was_open[claim]:
            problems.append(f"conflict closed without a resolved line: - {claim}")
        if still_open[claim] + closed[claim] > was_open[claim]:
            problems.append(f"a ⚠ conflict that wasn't on the old page: - {claim}")
    return problems


def check_frame(old, new):
    # (k) the page frame stays word for word: every line that isn't a bullet (the title, Type:, Also called:, In:,
    # Days:, the headings), and every ## Visits line.
    new_lines = {line.strip() for line in new.splitlines()}
    problems = [f"line gone: {line.strip()}" for line in old.splitlines()
                if line.strip() and not BULLET.match(line) and line.strip() not in new_lines]
    problems += [f"visit gone: - {text}" for text in visit_lines(old) if text not in visit_lines(new)]
    return problems


def run_consolidation_checks(path, old_pages, new, removed):
    # Every consolidation check, plus the old ones that still apply. Returns {check name: [problems]}.
    old = old_pages[path]
    change = [{"path": path, "content": new}]
    return {
        "(b) every fact has a source": check_sources(change),
        "(c) every link has a page": check_links(change, old_pages),
        "(g) no evidence lost": check_removals(path, old_pages, new, removed),
        "(h) no new facts": check_new_facts(new, old_pages),
        "(i) history kept": check_history(old, new, removed),
        "(j) conflicts close only when resolved": check_conflicts(old, new),
        "(k) page frame kept": check_frame(old, new),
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

    # Consolidation: one good tidy of a made-up cafe page, then one bad tidy per check.
    def s(date, raw=None, who="stated by Raghu"):
        return f"({who}, {date}; raw/{raw or date}.md)"

    cafe = "wiki/places/example-cafe.md"
    small = f"Small cafe near the bus stand. {s('2025-03-04')}"
    tiny = f"Tiny cafe close to the bus stand. {s('2025-03-04')}"
    who_runs = f"⚠ The entry does not say who runs it. {s('2025-03-03', who='inferred: no owner named')}"
    run_by_long = f"Run by [[Example Person]], who made Raghu a free coffee on [[2025-03-04]] and talked for an hour. {s('2025-03-04')}"
    run_by = f"Run by [[Example Person]]; coffee together on [[2025-03-04]]. {s('2025-03-04')}"
    town = f"Is in [[Example Town]]. {s('2025-03-05')}"
    town_fix = f"corrected 2025-03-05, before: ⚠ The entry does not say which town it is in. {s('2025-03-04', who='inferred: no town named')}"
    chai_fix = f"corrected 2025-03-05, before: Serves only coffee. {s('2025-03-04')}"
    closes_conflict = f"⚠ conflict: closes at 5 pm. {s('2025-03-05', who='said by a guard')}"
    resolved = f"resolved 2025-03-06: closes at 5 pm, as the guard said; it was shut by 5 pm on 2025-03-06. {s('2025-03-06')}"
    opens_conflict = f"⚠ conflict: opens at 8 am. {s('2025-03-05', who='said by [[Example Person]]')}"
    visit_1 = f"2025-03-04: visited; met [[Example Person]] here. {s('2025-03-04')}"
    visit_2 = f"2025-03-06: found it shut by 5 pm. {s('2025-03-06')}"
    frame = "# Example Cafe\n\nType: place\nAlso called: the blue cafe\nIn: [[Example Town]]\n\n## Facts\n"
    old_cafe = frame + "\n".join([
        f"- {small}", f"- {tiny}", f"- {who_runs}", f"- {run_by_long}", f"- {town}", f"  - {town_fix}",
        f"- Serves chai. {s('2025-03-05')}", f"  - {chai_fix}",
        f"- Closes at 6 pm. {s('2025-03-04', who='said by [[Example Person]]')}", f"  - {closes_conflict}",
        f"- Opens at 7 am. {s('2025-03-05', who='said by a guard')}", f"  - {opens_conflict}",
        "", "## Visits", f"- {visit_1}", f"- {visit_2}",
    ]) + "\n"
    good_cafe = (old_cafe
                 .replace(f"- {tiny}\n", "").replace(f"- {who_runs}\n", "").replace(run_by_long, run_by)
                 .replace(f"  - {town_fix}\n", "")
                 .replace(f"  - {closes_conflict}\n", f"  - {resolved}\n    - before: {closes_conflict}\n")
                 .replace("\n\n## Visits", "\n- Keeps drawing Raghu back. (inferred: two visits, 2025-03-06; raw/2025-03-04.md, raw/2025-03-06.md)\n"
                          f"  - evidence: first visit, met [[Example Person]]. {s('2025-03-04')}\n"
                          f"  - evidence: came back and found it shut. {s('2025-03-06')}\n\n## Visits"))
    good_removed = [
        {"line": tiny, "reason": f"merged into: {small}"},
        {"line": who_runs, "reason": f"answered by: {run_by}"},
        {"line": run_by_long, "reason": "duplicate of [[2025-03-04]]"},
        {"line": town_fix, "reason": f"answered by: {town}"},
    ]
    pages = {
        cafe: old_cafe,
        person: old[person],
        "wiki/places/example-town.md": "# Example Town\n\nType: place\n",
        "wiki/days/2025-03-04.md": "# 2025-03-04\n\nType: day\n\n## What happened\n"
                                   f"- Coffee at [[Example Cafe]] with [[Example Person]], who made it free. {s('2025-03-04')}\n",
    }

    def without(reason_line):
        return [item for item in good_removed if item["line"] != reason_line]

    def reason_for(line, reason):
        return without(line) + [{"line": line, "reason": reason}]

    tidy_cases = {
        "good: a proper tidy": (good_cafe, good_removed),
        "bad: removed with no reason": (good_cafe, without(tiny)),
        "bad: duplicate of a person": (good_cafe, reason_for(run_by_long, "duplicate of [[Example Person]]")),
        "bad: merge drops the links": (good_cafe, reason_for(run_by_long, f"merged into: {small}")),
        "bad: a new fact": (good_cafe.replace("\n\n## Visits", f"\n- Has wifi. {s('2025-03-07')}\n\n## Visits"), good_removed),
        "bad: pattern with 1 evidence": (good_cafe.replace(f"  - evidence: came back and found it shut. {s('2025-03-06')}\n", ""), good_removed),
        "bad: a correction removed": (good_cafe.replace(f"  - {chai_fix}\n", ""), good_removed + [{"line": chai_fix, "reason": "merged into: x"}]),
        "bad: a conflict dropped": (good_cafe.replace(f"  - {opens_conflict}\n", ""), good_removed),
        "bad: resolved by older news": (good_cafe.replace(resolved, resolved.replace(s("2025-03-06"), s("2025-03-04", who="said by [[Example Person]]"))), good_removed),
        "bad: Also called changed": (good_cafe.replace("Also called: the blue cafe", "Also called: the blue cafe, BC"), good_removed),
        "bad: a visit removed": (good_cafe.replace(f"- {visit_1}\n", ""), good_removed + [{"line": visit_1, "reason": "duplicate of [[2025-03-04]]"}]),
    }
    print()
    for name, (new_cafe, removed_list) in tidy_cases.items():
        results = run_consolidation_checks(cafe, pages, new_cafe, removed_list)
        failed = [check for check, problems in results.items() if problems]
        print(f"{name:<30} -> {', '.join(failed) or 'all passed'}")
        if name.startswith("good") and failed:
            print("\n".join(f"   {p}" for check in failed for p in results[check]))
