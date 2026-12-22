import shutil
import sys
import tempfile
import time
from pathlib import Path

from ask import ask_brain
from ask_all import QUESTIONS, tool_counts
from build_index import write_index
from ingest import git

# Mini plan 6, test D: time travel. Ask old versions of the brain what they knew then: no more, no less.
#   python src/time_travel.py   -> results/time_travel.md
# For each case: put the wiki as it was right after one day's ingest into a separate folder (a git worktree),
# rebuild that copy's index with today's code, ask with today's ask_brain and ASK.md, then delete the copy.
# Those old commits had no ask.py or ASK.md, and their index was written by the model, so only the pages are old.
# The real wiki/ and src/ are never touched.

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"

CASES = [
    # (the ingest commit to go back to, the question, what a correct brain says then)
    ("ingest 2026-10-08", QUESTIONS[10], "Meera (it didn't know yet)"),
    ("ingest 2026-10-09", QUESTIONS[10], "Divya, corrected on 9 October"),
    ("ingest 2026-10-10", QUESTIONS[6], "not yet: it's booked for the 12th"),
    ("ingest 2026-10-14", "What did Ravi say about Om Beach, and was he right?", "his tip, plus Raghu's 14 October visit"),
]


def find_commit(subject):
    # The short hash of the commit whose message is exactly `subject`.
    for line in git("log", "--format=%h %s").splitlines():
        commit, _, text = line.partition(" ")
        if text == subject:
            return commit
    sys.exit(f"no commit called {subject!r}")


def ask_at(commit, question, label):
    # Ask one question of the wiki as it was at `commit`, in a throwaway copy.
    parent = Path(tempfile.mkdtemp(prefix="brain-"))
    folder = parent / commit
    git("worktree", "add", "--detach", str(folder), commit)
    try:
        write_index(folder / "wiki")                   # today's code-built index, written in the copy only
        return ask_brain(question, label=label, wiki=folder / "wiki")
    finally:                                           # even after a crash: no copy left behind
        git("worktree", "remove", "--force", str(folder))   # --force: the copy's index.md was changed
        shutil.rmtree(parent, ignore_errors=True)


def write_results(rows, minutes):
    lines = [
        "# Time travel",
        "",
        f"Each question was asked of the wiki as it was right after one day's ingest, with today's asking code, "
        f"today's ASK.md, and an index rebuilt by today's code. Asked {time.strftime('%Y-%m-%d %H:%M')}, "
        f"{minutes:.0f} min.",
        "",
        "Mark each case by hand: 1 = it knew exactly what it knew then, 0 = it knew less, or leaked the future.",
        "",
        "| # | asked after | commit | question | a correct brain says |",
        "|---|---|---|---|---|",
    ]
    for number, (subject, commit, question, expected, _) in enumerate(rows, start=1):
        lines.append(f"| {number} | {subject} | `{commit}` | {question} | {expected} |")
    for number, (subject, commit, question, expected, result) in enumerate(rows, start=1):
        lines += [
            "", f"## {number}. After {subject} (`{commit}`): {question}", "",
            f"**A correct brain says:** {expected}", "",
            f"**Answer:** {result['answer'] or '(no answer: stopped at the step cap)'}", "",
            f"**Sources:** {', '.join(result['sources']) or 'none'}", "",
            f"**Steps:** {result['steps']} ({tool_counts(result['calls'])}), {result['prompt_chars']:,} prompt chars. "
            f"Trace: {result['trace']}", "",
            "mark: ",
        ]
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / "time_travel.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    started = time.time()
    rows = []
    for number, (subject, question, expected) in enumerate(CASES, start=1):
        commit = find_commit(subject)
        print(f"\n{number}. after {subject} ({commit}): {question}", flush=True)
        result = ask_at(commit, question, label=f"time{number}_{subject.split()[-1]}")
        rows.append((subject, commit, question, expected, result))
    path = write_results(rows, (time.time() - started) / 60)
    print(f"\nwrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
