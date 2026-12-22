import json
import random
import re
import sys
import time
from collections import Counter
from pathlib import Path

from ingest import cut_json
from llm import MODEL, ask

# Mini plan 6, test B: mark every answer, the brain's and the baseline's, against the hidden key, tests/answers.md.
#   python src/mark_answers.py --sample    -> results/check_answers.md: 5 answers for the owner to mark first
#   python src/mark_answers.py             -> results/marks.md and results/marks.json: all 66 answers marked
#   python src/mark_answers.py --compare   -> the owner's marks next to the judge's
# Only this script reads the key, while it runs: the coding agent never opens it. Nothing here saves a prompt,
# because every prompt has the key in it. The judge is blind: it isn't told whether the brain or the baseline answered.

ROOT = Path(__file__).resolve().parent.parent
KEY = ROOT / "tests" / "answers.md"
RESULTS = ROOT / "results"
MARKS = RESULTS / "marks.json"
CHECK = RESULTS / "check_answers.md"
CHECK_WHICH = RESULTS / "check_answers.json"     # which side, run and question each sampled answer is (kept apart)
SIDES = {
    "brain": ["answers_v4_run1", "answers_v4_run2", "answers_v4_run3"],
    "baseline": ["baseline_run1", "baseline_run2", "baseline_run3"],
}
TRAPS = ("handled", "fell", "none")
SAMPLE_SIZE = 5
SEED = 6

RULES = """You mark one answer from a memory system about Raghu's travel journal. "I" in a question means Raghu.
The answer key below has an entry for each of the 11 questions: the golden answer and a note on the question's
trap. Use only the entry for the question you are given.

Marks:
- 2: correct and complete: everything the golden answer needs is there, and nothing contradicts it.
- 1: partly right: something the golden answer needs is missing, or there is a small error.
- 0: wrong, or it fell into the trap.
Extra true details the key doesn't mention don't lower the mark; a claim that contradicts the key does.
Mark only what the answer says, not how it cites its sources.

Trap: "handled" if the answer avoids the trap the key describes, "fell" if it falls into it, "none" if the key
gives no trap for this question."""

TASK = """<task>
Reply with one JSON object only, no other text, no code fences:
{"mark": 2, "trap": "handled", "why": "<one line>"}
</task>"""


def load_answers():
    # Every answer to mark: [{"side", "run", "q", "question", "answer", "prompt_chars"}], 6 files x 11 questions.
    items = []
    for side, files in SIDES.items():
        for run, name in enumerate(files, start=1):
            for q, result in enumerate(json.loads((RESULTS / f"{name}.json").read_text(encoding="utf-8")), start=1):
                items.append({"side": side, "run": run, "q": q, "question": result["question"],
                              "answer": result["answer"] or "(no answer)", "prompt_chars": result["prompt_chars"]})
    return items


def build_prompt(key, item):
    return "\n\n".join([
        f"<rules>\n{RULES}\n</rules>",
        f"<answer_key>\n{key}\n</answer_key>",
        f"<question {item['q']}>\n{item['question']}\n</question {item['q']}>",
        f"<answer>\n{item['answer']}\n</answer>",
        TASK,
    ])


def mark_one(key, item):
    # One judge call. Code checks the reply: a mark that isn't 0, 1 or 2, or an unknown trap word, becomes None.
    try:
        data = cut_json(ask(build_prompt(key, item)))
    except RuntimeError as error:
        data = {"why": f"no mark: {error}"}
    mark = str(data.get("mark", ""))
    trap = str(data.get("trap", "")).strip().lower()
    return {**item, "mark": int(mark) if mark in ("0", "1", "2") else None,
            "trap": trap if trap in TRAPS else None, "why": str(data.get("why", "")).strip()}


def cell(row):
    # "2", "0 (fell)", or "?" when the judge gave no valid mark
    text = "?" if row["mark"] is None else str(row["mark"])
    return text + (" (fell)" if row["trap"] == "fell" else "")


def side_numbers(rows, side):
    # The numbers for the final table: average total /22, traps handled, spread between runs, prompt chars.
    mine = [row for row in rows if row["side"] == side]
    totals = [sum(row["mark"] or 0 for row in mine if row["run"] == run) for run in (1, 2, 3)]
    handled = [sum(row["trap"] == "handled" for row in mine if row["run"] == run) for run in (1, 2, 3)]
    with_trap = [sum(row["trap"] in ("handled", "fell") for row in mine if row["run"] == run) for run in (1, 2, 3)]
    return {
        "totals": totals,
        "average": sum(totals) / 3,
        "handled": handled,
        "with_trap": with_trap,
        "spread": max(totals) - min(totals),
        "chars": sum(row["prompt_chars"] for row in mine) / len(mine),
    }


def write_report(rows, minutes):
    brain, base = side_numbers(rows, "brain"), side_numbers(rows, "baseline")
    marks = {(row["side"], row["run"], row["q"]): row for row in rows}
    missing = sum(row["mark"] is None for row in rows)
    lines = [
        "# Marks",
        "",
        f"Marked {time.strftime('%Y-%m-%d %H:%M')} by {MODEL}, {minutes:.0f} min: {len(rows)} answers against "
        f"tests/answers.md. The judge wasn't told which side wrote an answer."
        + (f" ⚠ {missing} answers got no valid mark (counted as 0)." if missing else ""),
        "",
        "| | brain (v4) | baseline |",
        "|---|---|---|",
        f"| average mark /22 (3 runs) | {brain['average']:.1f} | {base['average']:.1f} |",
        f"| totals per run | {' / '.join(map(str, brain['totals']))} | {' / '.join(map(str, base['totals']))} |",
        f"| traps handled, per run | {' / '.join(f'{h} of {t}' for h, t in zip(brain['handled'], brain['with_trap']))} "
        f"| {' / '.join(f'{h} of {t}' for h, t in zip(base['handled'], base['with_trap']))} |",
        f"| run-to-run spread (best total - worst) | {brain['spread']} | {base['spread']} |",
        f"| prompt chars per question | {brain['chars']:,.0f} | {base['chars']:,.0f} |",
        "",
        "## Per question",
        "",
        "2 correct and complete, 1 partial, 0 wrong or fell into the trap. \"(fell)\": fell into the trap.",
        "",
        "| Q | brain 1 | brain 2 | brain 3 | brain avg | baseline 1 | baseline 2 | baseline 3 | baseline avg |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for q in range(1, 12):
        row = [f"Q{q}"]
        for side in SIDES:
            runs = [marks[(side, run, q)] for run in (1, 2, 3)]
            row += [cell(r) for r in runs] + [f"{sum(r['mark'] or 0 for r in runs) / 3:.1f}"]
        lines.append("| " + " | ".join(row) + " |")

    lines += ["", "## Why"]
    for q in range(1, 12):
        lines += ["", f"### Q{q}. {marks[('brain', 1, q)]['question']}", ""]
        for side in SIDES:
            for run in (1, 2, 3):
                r = marks[(side, run, q)]
                lines.append(f"- {side} {run}: **{cell(r)}**, trap {r['trap'] or '?'}. {r['why']}")
    (RESULTS / "marks.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    MARKS.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


def write_sample():
    # 5 answers to 5 different questions, from both sides, for the owner to mark before the judge runs.
    # The file doesn't say which side wrote each answer; check_answers.json does, for --compare.
    if CHECK.exists():
        sys.exit(f"{CHECK.relative_to(ROOT)} already exists (maybe with your marks in it): delete it first")
    items = load_answers()
    rng = random.Random(SEED)
    picked = [rng.choice([item for item in items if item["q"] == q]) for q in rng.sample(range(1, 12), SAMPLE_SIZE)]
    out = [
        "# Check the answer judge",
        "",
        "Mark these answers yourself, with tests/answers.md open, before the judge runs: write 2 / 1 / 0 after",
        "\"your mark:\" and handled / fell / none after \"your trap:\". Then run python src/mark_answers.py,",
        "and then python src/mark_answers.py --compare",
    ]
    for number, item in enumerate(picked, start=1):
        out += ["", f"## {number}. Q{item['q']}. {item['question']}", "", item["answer"], "", "your mark: ", "your trap: "]
    CHECK.write_text("\n".join(out) + "\n", encoding="utf-8")
    CHECK_WHICH.write_text(json.dumps([[i["side"], i["run"], i["q"]] for i in picked]), encoding="utf-8")
    print(f"wrote {CHECK.relative_to(ROOT)}: {len(picked)} answers to mark")


def compare():
    rows = {(row["side"], row["run"], row["q"]): row for row in json.loads(MARKS.read_text(encoding="utf-8"))}
    which = json.loads(CHECK_WHICH.read_text(encoding="utf-8"))
    text = CHECK.read_text(encoding="utf-8")
    yours = list(zip(re.findall(r"^your mark:([^\n]*)$", text, re.MULTILINE),
                     re.findall(r"^your trap:([^\n]*)$", text, re.MULTILINE)))
    if len(yours) != len(which) or any(not m.strip() or not t.strip() for m, t in yours):
        sys.exit("some answers have no mark or trap yet: mark all of them first")
    disagree = 0
    for number, ((side, run, q), (mark, trap)) in enumerate(zip(which, yours), start=1):
        row = rows[(side, run, q)]
        same = mark.strip() == str(row["mark"])
        disagree += not same
        print(f"{number}. Q{q} ({side} {run})  you: {mark.strip()}, trap {trap.strip()}   "
              f"judge: {row['mark']}, trap {row['trap']}   {'same' if same else 'DIFFERENT'}")
        if not same:
            print(f"   judge's why: {row['why']}")
    print(f"\ndisagree on {disagree} of {len(which)}: " + (
        "the judge can be trusted on these." if disagree <= 1
        else "more than 1, so fix the judge's rules before trusting its marks."))


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--sample"]:
        return write_sample()
    if sys.argv[1:] == ["--compare"]:
        return compare()
    key = KEY.read_text(encoding="utf-8")           # read here, sent to the judge, never printed or saved
    items = load_answers()
    started = time.time()
    rows = []
    print(f"marking {len(items)} answers with {MODEL}, one call each", flush=True)
    for number, item in enumerate(items, start=1):
        rows.append(mark_one(key, item))
        print(f"{number}/{len(items)} {item['side']} run {item['run']} Q{item['q']}: {cell(rows[-1])}", flush=True)
    write_report(rows, (time.time() - started) / 60)
    print("\nwrote results/marks.md and results/marks.json")


if __name__ == "__main__":
    main()
