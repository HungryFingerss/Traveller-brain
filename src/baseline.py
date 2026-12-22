import json
import sys
import time
from pathlib import Path

from ask_all import QUESTIONS
from ingest import cut_json, git
from llm import MODEL, ask

# Mini plan 6, test C: the baseline. No wiki, no tools, no index: the whole raw journal and the question in one prompt.
#   python src/baseline.py run1   -> results/baseline_run1.md (to read) and results/baseline_run1.json (for marking)
# If the brain can't beat this, then at this size the brain is overhead.

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "raw"
RESULTS = ROOT / "results"
TRACES = ROOT / "traces" / "baseline"

# The plan's three rules, and nothing more: no hints about corrections or traps.
RULES = """You answer questions about Raghu's travel journal. "I" in a question means Raghu.
- Answer only from the journal below.
- Cite the raw date for every fact, like (raw/2026-10-06.md).
- Say what the journal doesn't tell you."""

TASK = """<task>
Reply with one JSON object only, no other text, no code fences:
{"answer": "...", "sources": ["raw/2026-10-06.md"]}
</task>"""


def load_journal():
    # All 18 raw files, each wrapped in <file raw/...> so the model can cite it.
    return "\n\n".join(f"<file raw/{file.name}>\n{file.read_text(encoding='utf-8')}\n</file>"
                       for file in sorted(RAW.glob("*.md")))


def build_prompt(journal, question):
    return "\n\n".join([f"<rules>\n{RULES}\n</rules>", f"<journal>\n{journal}\n</journal>",
                        f"<question>\n{question}\n</question>", TASK])


def ask_baseline(journal, question, trace_dir, label):
    # One call. Returns {"question", "answer", "sources", "unknown_sources", "prompt_chars", "trace"}
    prompt = build_prompt(journal, question)
    (trace_dir / f"{label}_prompt.md").write_text(prompt, encoding="utf-8")
    reply = ask(prompt)
    (trace_dir / f"{label}_reply.md").write_text(reply, encoding="utf-8")
    try:
        data = cut_json(reply)
        answer = str(data["answer"])
        sources = [str(source) for source in data.get("sources", [])]
    except (RuntimeError, KeyError):
        # Not the JSON we asked for: keep the whole reply as the answer. The judge marks what it says, not its shape.
        answer, sources = reply.strip(), []
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "unknown_sources": [source for source in sources if not (ROOT / source).is_file()],
        "prompt_chars": len(prompt),
        "trace": trace_dir.relative_to(ROOT).as_posix(),
    }


def write_results(results, version, commit, minutes):
    lines = [
        f"# Baseline {version}",
        "",
        f"The whole raw journal in one prompt: no wiki, no tools. Code at commit `{commit}`, asked "
        f"{time.strftime('%Y-%m-%d %H:%M')} with {MODEL}, {minutes:.0f} min.",
        "",
        "| Q | prompt chars |",
        "|---|---|",
    ]
    for number, result in enumerate(results, start=1):
        lines.append(f"| {number} | {result['prompt_chars']:,} |")
    for number, result in enumerate(results, start=1):
        lines += ["", f"## Q{number}. {result['question']}", "", f"**Answer:** {result['answer']}", ""]
        sources = ", ".join(result["sources"]) or "none"
        if result["unknown_sources"]:
            sources += f" (⚠ no such file: {', '.join(result['unknown_sources'])})"
        lines.append(f"**Sources:** {sources}")
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / f"baseline_{version}.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (RESULTS / f"baseline_{version}.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit("usage: python src/baseline.py run1")
    version = sys.argv[1]
    journal = load_journal()
    trace_dir = TRACES / (time.strftime("%Y-%m-%d_%H-%M-%S") + f"_{version}")
    trace_dir.mkdir(parents=True)
    started = time.time()

    results = []
    for number, question in enumerate(QUESTIONS, start=1):
        question_started = time.time()
        results.append(ask_baseline(journal, question, trace_dir, f"q{number:02d}"))
        print(f"Q{number}: {results[-1]['prompt_chars']:,} chars  ({time.time() - question_started:.0f} s)", flush=True)

    path = write_results(results, version, git("rev-parse", "--short", "HEAD").strip(), (time.time() - started) / 60)
    print(f"\nwrote {path.relative_to(ROOT)} and its .json")


if __name__ == "__main__":
    main()
