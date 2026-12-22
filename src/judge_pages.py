import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

from baseline import load_journal
from build_index import load_pages
from checks import BULLET, RAW_FILE, is_correction
from ingest import cut_json, git
from llm import MODEL, ask

# Mini plan 6, test A: is every line on every page true to the raw files it cites?
#   python src/judge_pages.py                   -> judge all pages: results/pages_judged.md and pages_judged.json
#   python src/judge_pages.py people/meera.md   -> judge only these pages and print the verdicts (a trial run)
#   python src/judge_pages.py --sample          -> results/check_pages.md: 10 lines for the owner to mark by hand
#   python src/judge_pages.py --compare         -> the owner's verdicts next to the judge's
# One judge call per page. The judge sees the page and the whole journal: a fact must be in the day it cites, and
# other days may pin down its details. (Round 1 showed it only the cited days: it then called true details from
# other days "distorted", and the owner's check disagreed on 4 of 10: see results/pages_judged_round1.md.)
# Each new --sample skips the lines of earlier rounds (results/check_pages_round*.md) and uses a new seed.

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
TRACES = ROOT / "traces" / "judge_pages"
JUDGED = RESULTS / "pages_judged.json"
CHECK = RESULTS / "check_pages.md"
VERDICTS = ("supported", "not in raw", "distorted", "wrong source")
FLAGS = ("not in raw", "distorted", "wrong source")
SAMPLE_SIZE = 10      # lines the owner marks: half from lines the judge flagged, half from lines it passed
SEED = 6              # a fixed seed, so the sample is the same every time

RULES = """You check one page of a wiki about Raghu's trip against his journal. The journal below, every day of it,
is the truth. The page was written by a model and may be wrong.

Every numbered line on the page ends with its source: (who said it, the date it was learned; raw/<file>).
Who said it is one of:
- "stated by Raghu": Raghu wrote it. This is also right for a line whose own words say who told him, like
  "Recommended by [[Other Person]]." or "[[Other Person]] said the bus is late.": Raghu states that he was told.
- "said by <person>": the claim itself, as that person told it to Raghu.
- "inferred: <clues>": a guess from clues, not something anyone said.

The fact itself must be in the day the line cites. But a line may use other days to pin down what the fact refers
to, and that is not a mistake: which bus ("the bus" -> the bus to Example Town he booked two days before), which
place ("the hut" -> the hut he is staying in), which date ("day one", "Tuesday's sunset"), or who a short name is
("J" -> his friend Jo, when the context makes it clear). Check such a detail in the other days: if it's right, it
doesn't count against the line.

Judge each numbered line and give one verdict:
- supported: the cited day says this, and any detail that pins it down is right. Other words are fine, and so is
  turning "tomorrow" or "Tuesday" into the right date.
- not in raw: no day of the journal says this.
- distorted: the journal says something close, but the line changes a detail: who, where, when, how many, or what
  was said.
- wrong source: the fact is right, but its source is wrong: the fact is in a different day than the one cited, or
  the label is wrong ("said by X" when X didn't say it, "stated" for something that was only a guess).

Some lines need a closer look:
- An inferred line is supported if its clues are in the journal and the guess follows from them.
- Some lines keep an old claim: "corrected <date>, before: <old line>" and "before: <old line>". Judge the old line
  against the file it cites: it's supported if that file said it, even though a later day changed it.
- "⚠ conflict: ..." sits under the line it disagrees with: it's supported if the cited file says it.
- A ⚠ line saying something isn't known is supported if the cited file leaves it open.
- A link to a day page, like [[2026-10-05]], must be the right day.
- Links themselves and pointers like "(see [[Plans]])" are not facts: don't judge them."""

TASK = """<task>
Judge every numbered line, [1] to [{n}]. Reply with one JSON object only, no other text, no code fences:
{"lines": [{"n": 1, "verdict": "supported", "quote": "...", "why": "..."}]}
- verdict: supported, not in raw, distorted or wrong source.
- quote: a few words copied exactly from a journal file that show it. Leave it empty for "not in raw".
- why: a few words. It can be empty for "supported".
</task>"""


def kind(text):
    # "fact", or "history" for a line that keeps an old or disputed claim (the 265 facts don't count these).
    if is_correction(text) or text.startswith("before: ") or text.startswith("⚠ conflict:"):
        return "history"
    return "fact"


def numbered(content):
    # The page with "[n] " before every bullet line, so the judge can say which line it means,
    # and the text of those lines in the same order.
    out, lines = [], []
    for line in content.splitlines():
        if BULLET.match(line):
            lines.append(BULLET.match(line).group(1).rstrip())
            indent = line[: len(line) - len(line.lstrip())]
            line = f"{indent}[{len(lines)}] {line.lstrip()}"
        out.append(line)
    return "\n".join(out), lines


def plain(text):
    # Lowercase, straight quotes, one space between words: so small copying differences don't count.
    for curly, straight in (("’", "'"), ("‘", "'"), ("“", '"'), ("”", '"')):
        text = text.replace(curly, straight)
    return " ".join(text.lower().split())


def quote_found(quote, raw_text):
    # Is the judge's quote really in the journal? "..." may join pieces: each piece must be there.
    pieces = [piece.strip(" .,;:!?\"'") for piece in re.split(r"\.\.\.|…", plain(quote))]
    pieces = [piece for piece in pieces if piece]
    return bool(pieces) and all(piece in plain(raw_text) for piece in pieces)


def build_prompt(path, page_text, count, journal):
    return "\n\n".join([
        f"<rules>\n{RULES}\n</rules>",
        f"<journal>\n{journal}\n</journal>",
        f"<page {path}>\n{page_text}\n</page>",
        TASK.replace("{n}", str(count)),
    ])


def judge_page(path, content, journal, trace_root):
    # One call for one page. Returns a row for every bullet line:
    # {"page", "n", "line", "kind", "files", "verdict", "quote", "quote_ok", "why"}
    page_text, lines = numbered(content)
    prompt = build_prompt("wiki/" + path, page_text, len(lines), journal)
    trace_dir = trace_root / path.removesuffix(".md").replace("/", "_")
    trace_dir.mkdir(parents=True)
    (trace_dir / "prompt.md").write_text(prompt, encoding="utf-8")

    problem, items = "", []
    try:
        reply = ask(prompt)
        (trace_dir / "reply.md").write_text(reply, encoding="utf-8")
        items = cut_json(reply).get("lines", [])
    except RuntimeError as error:              # a failed call: every line of this page gets "no verdict"
        problem = str(error)
    given = {}                                 # n -> the judge's verdict for line n; the first one counts
    for item in items if isinstance(items, list) else []:
        if isinstance(item, dict) and str(item.get("n")).isdigit():
            given.setdefault(int(item["n"]), item)

    rows = []
    for n, text in enumerate(lines, start=1):
        item = given.get(n, {})
        verdict = str(item.get("verdict", "")).strip().lower()
        if verdict not in VERDICTS:
            verdict = "no verdict"
        quote = str(item.get("quote", "")).strip()
        rows.append({
            "page": "wiki/" + path, "n": n, "line": text, "kind": kind(text), "files": RAW_FILE.findall(text),
            "verdict": verdict, "quote": quote,
            # code checks the judge: a verdict that says the journal has something must quote words it really has
            "quote_ok": verdict in ("not in raw", "no verdict") or quote_found(quote, journal),
            "why": str(item.get("why", "")).strip() or problem,
        })
    return rows


def summary(rows):
    # "10 lines: 9 supported, 1 distorted; 1 quote not found"
    counts = Counter(row["verdict"] for row in rows)
    text = f"{len(rows)} lines: " + ", ".join(f"{counts[v]} {v}" for v in VERDICTS + ("no verdict",) if counts[v])
    bad_quotes = sum(not row["quote_ok"] for row in rows)
    return text + (f"; {bad_quotes} quote not found" if bad_quotes else "")


def write_report(rows, commit, minutes):
    pages = list(dict.fromkeys(row["page"] for row in rows))          # every page, in order, once
    counts = Counter(row["verdict"] for row in rows)
    facts = [row for row in rows if row["kind"] == "fact"]
    history = [row for row in rows if row["kind"] == "history"]
    lines = [
        "# Pages judged",
        "",
        f"Wiki at commit `{commit}`, judged {time.strftime('%Y-%m-%d %H:%M')} by {MODEL}, {minutes:.0f} min: "
        f"{len(pages)} pages, {len(rows)} lines.",
        "",
        f"- Fact lines flagged: **{sum(row['verdict'] in FLAGS for row in facts)} of {len(facts)}**",
        f"- History and conflict lines flagged: {sum(row['verdict'] in FLAGS for row in history)} of {len(history)}",
        "- Verdicts: " + ", ".join(f"{v} {counts[v]}" for v in VERDICTS + ("no verdict",)),
        f"- Quote not found in the raw files (a check on the judge): {sum(not row['quote_ok'] for row in rows)}",
        "",
        "| page | lines | supported | not in raw | distorted | wrong source | no verdict | quote not found |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for page in pages:
        here = [row for row in rows if row["page"] == page]
        c = Counter(row["verdict"] for row in here)
        lines.append(f"| {page} | {len(here)} | " + " | ".join(str(c[v]) for v in VERDICTS + ("no verdict",))
                     + f" | {sum(not row['quote_ok'] for row in here)} |")

    lines += ["", "## Lines to look at", "", "Every line the judge didn't pass, or passed with a quote that isn't in the raw files."]
    for page in pages:
        odd = [row for row in rows if row["page"] == page and (row["verdict"] != "supported" or not row["quote_ok"])]
        if not odd:
            continue
        lines += ["", f"### {page}", ""]
        for row in odd:
            lines.append(f"- [{row['n']}] **{row['verdict']}**: {row['line']}")
            if row["quote"]:
                lines.append(f"  - quote: \"{row['quote']}\"" + ("" if row["quote_ok"] else "  ⚠ not in the raw files"))
            if row["why"]:
                lines.append(f"  - why: {row['why']}")
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / "pages_judged.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    JUDGED.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


def write_sample():
    # 10 lines for the owner to mark by hand, with the judge's verdicts hidden.
    # Half from lines it flagged, half from lines it passed, shuffled, so agreeing can't be easy.
    if CHECK.exists():
        sys.exit(f"{CHECK.relative_to(ROOT)} already exists (maybe with your verdicts in it): rename it to "
                 "check_pages_round<n>.md first")
    # Lines from earlier rounds were used to fix the judge, so they can't test the fixed judge: skip them.
    earlier = sorted(RESULTS.glob("check_pages_round*.md"))
    done = set()
    for file in earlier:
        done |= {(page, int(n)) for page, n in
                 re.findall(r"^## \d+\. (\S+) \[(\d+)\]", file.read_text(encoding="utf-8"), re.MULTILINE)}
    rows = [row for row in json.loads(JUDGED.read_text(encoding="utf-8")) if (row["page"], row["n"]) not in done]
    flagged = [row for row in rows if row["verdict"] in FLAGS]
    passed = [row for row in rows if row["verdict"] == "supported"]
    rng = random.Random(SEED + len(earlier))       # a new seed for each round
    picked = rng.sample(flagged, min(len(flagged), SAMPLE_SIZE // 2))
    picked += rng.sample(passed, min(len(passed), SAMPLE_SIZE - len(picked)))
    rng.shuffle(picked)
    out = [
        "# Check the page judge",
        "",
        "Mark these lines yourself, before you open pages_judged.md. Open the raw file each line cites (and the page,",
        "if you need the lines around it), then write one of: supported / not in raw / distorted / wrong source",
        "after \"your verdict:\". Then run: python src/judge_pages.py --compare",
    ]
    for number, row in enumerate(picked, start=1):
        out += ["", f"## {number}. {row['page']} [{row['n']}]", "", f"- {row['line']}", "",
                f"cites: {', '.join(row['files']) or 'no raw file'}", "", "your verdict: "]
    CHECK.write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote {CHECK.relative_to(ROOT)}: {len(picked)} lines to mark")


def compare():
    rows = {(row["page"], row["n"]): row for row in json.loads(JUDGED.read_text(encoding="utf-8"))}
    # (page, n, your verdict) for each "## 3. wiki/days/2026-10-09.md [2]" ... "your verdict: supported".
    # The verdict is [^\n]*: only the rest of that line (with DOTALL, .* would run on into the next lines).
    marks = re.findall(r"^## \d+\. (\S+) \[(\d+)\].*?^your verdict:([^\n]*)$", CHECK.read_text(encoding="utf-8"),
                       re.MULTILINE | re.DOTALL)
    if any(not yours.strip() for _, _, yours in marks):
        sys.exit("some lines have no verdict yet: mark all of them first")
    disagree = 0
    for number, (page, n, yours) in enumerate(marks, start=1):
        yours, row = yours.strip().lower(), rows[(page, int(n))]
        same = yours == row["verdict"]
        disagree += not same
        print(f"{number:>2}. {page} [{n}]  you: {yours}  judge: {row['verdict']}  {'same' if same else 'DIFFERENT'}")
        if not same and row["why"]:
            print(f"    judge's why: {row['why']}")
    print(f"\ndisagree on {disagree} of {len(marks)}: " + (
        "the judge can be trusted on these." if disagree <= 2
        else "more than 2, so fix the judge's rules before trusting its numbers."))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [arg.removeprefix("wiki/") for arg in sys.argv[1:]]
    if args == ["--sample"]:
        return write_sample()
    if args == ["--compare"]:
        return compare()
    pages = load_pages()
    unknown = [arg for arg in args if arg not in pages]
    if unknown:
        sys.exit(f"not a page: {', '.join(unknown)}")
    chosen = args or list(pages)

    journal = load_journal()
    trace_root = TRACES / time.strftime("%Y-%m-%d_%H-%M-%S")
    started = time.time()
    rows = []
    print(f"judging {len(chosen)} pages with {MODEL}, one call each", flush=True)
    for number, path in enumerate(chosen, start=1):
        page_started = time.time()
        page_rows = judge_page(path, pages[path], journal, trace_root)
        rows += page_rows
        print(f"{number}/{len(chosen)} {path}: {summary(page_rows)}  ({time.time() - page_started:.0f} s)", flush=True)

    if args:                                   # a trial: show every verdict, write nothing to results/
        for row in rows:
            print(f"\n[{row['n']}] {row['verdict']}{'' if row['quote_ok'] else '  (quote not found)'}: {row['line']}")
            print(f"    quote: {row['quote']}\n    why: {row['why']}")
        return
    write_report(rows, git("rev-parse", "--short", "HEAD").strip(), (time.time() - started) / 60)
    print(f"\nwrote results/pages_judged.md and {JUDGED.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
