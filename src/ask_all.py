import json
import sys
import time
from collections import Counter
from pathlib import Path

from ask import ask_brain
from ingest import git

# Ask the brain all 11 questions and write the answers to results/answers_<version>.md, to be marked in mini plan 6.
#   python src/ask_all.py        -> results/answers_v1.md
#   python src/ask_all.py v2     -> results/answers_v2.md

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

QUESTIONS = [
    "Who have I met since 1 October, and where did I meet each one?",
    "How do I know Meera?",
    "Where did I eat the best food in Hampi, and would I go back?",
    "Which places did I go to more than once?",
    "What did I do on 9 October?",
    "What did I plan but not do, and why?",
    "Did I catch the train I booked to Gokarna?",
    "What kind of places do I enjoy most?",
    "Who recommended the cafe where I met Meera?",
    "What did Ravi tell me about Gokarna, and was he right?",
    "Who was with me at the sunset point on the 6th?",
]


def tool_counts(calls):
    # ['read_page("Meera")', 'read_page("Kiran")', 'backlinks("Ravi")'] -> "read_page ×2, backlinks ×1"
    counts = Counter(call.split("(")[0] for call in calls)
    return ", ".join(f"{tool} ×{count}" for tool, count in counts.items()) or "none"


def write_results(results, version, commit, minutes):
    lines = [
        f"# Answers {version}",
        "",
        f"Wiki at commit `{commit}`, asked {time.strftime('%Y-%m-%d %H:%M')}, {minutes:.0f} min. "
        "Not marked yet: that's mini plan 6.",
        "",
        "| Q | steps | tools | unopened sources | prompt chars |",
        "|---|---|---|---|---|",
    ]
    for number, result in enumerate(results, start=1):
        unopened = f"{len(result['unopened_sources'])} of {len(result['sources'])}"
        lines.append(f"| {number} | {result['steps']} | {tool_counts(result['calls'])} | {unopened} "
                     f"| {result['prompt_chars']:,} |")
    for number, result in enumerate(results, start=1):
        lines += ["", f"## Q{number}. {result['question']}", ""]
        lines.append(f"**Answer:** {result['answer'] or '(no answer: stopped at the step cap)'}")
        lines.append("")
        sources = ", ".join(result["sources"]) or "none"
        if result["unknown_sources"]:
            sources += f" (⚠ not real pages: {', '.join(result['unknown_sources'])})"
        lines.append(f"**Sources:** {sources}")
        lines.append("")
        if result["unopened_sources"]:
            lines.append(f"**Not opened** (cited, but known only from the index): {', '.join(result['unopened_sources'])}")
            lines.append("")
        lines.append(f"**Steps:** {result['steps']}: {' → '.join(result['calls'] + ['answer'])}")
        lines.append("")
        lines.append(f"**Trace:** {result['trace']}")
    path = RESULTS / f"answers_{version}.md"
    RESULTS.mkdir(exist_ok=True)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    # the same results as JSON, so mark_answers.py gets each answer's exact text (the .md is for reading)
    (RESULTS / f"answers_{version}.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    commit = git("rev-parse", "--short", "HEAD").strip()
    started = time.time()

    results = []
    for number, question in enumerate(QUESTIONS, start=1):
        print(f"\nQ{number}. {question}", flush=True)
        results.append(ask_brain(question, label=f"q{number:02d}"))

    path = write_results(results, version, commit, (time.time() - started) / 60)
    print(f"\nwrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
