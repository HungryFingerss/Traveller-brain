import json
import re
import sys
import time
from pathlib import Path

from ingest import cut_json
from llm import MODEL, ask
from tools import TOOLS, WIKI, find_title, load_pages

# Ask the brain one question: the model navigates the wiki with three tools, one call per step, then answers.
#   python src/ask.py "How do I know Meera?"
# Read-only: the wiki is read into memory once, and nothing here writes to wiki/.

ROOT = Path(__file__).resolve().parent.parent
TRACES = ROOT / "traces" / "ask"
MAX_STEPS = 8          # model calls; steps 1-7 may use a tool, step 8 must answer
LINE_FROM = re.compile(r"^\[\[(.+?)\]\]: ", re.MULTILINE)   # backlinks and search lines start with "[[Page]]: "

TASK = """<task>
This is step {step} of {max}. Reply with one JSON object only: a tool call, or the answer. No other text, no code fences.
</task>"""

LAST_TASK = """<task>
This is step {step} of {max}, the last one: no more tools. Answer now from what you have, and say what the brain
doesn't know. Reply with only: {"answer": "...", "sources": ["..."]}
</task>"""


def build_prompt(rules, index_text, question, steps, step_no):
    # Rules and index first (the same for every question, so they can be cached), then the question,
    # then every step so far, in order: why, the call, and what came back.
    parts = [f"<rules>\n{rules}\n</rules>", f"<index>\n{index_text}\n</index>", f"<question>\n{question}\n</question>"]
    for number, step in enumerate(steps, start=1):
        parts.append(f"<step {number}>\nwhy: {step['why']}\ncall: {step['call']}\nresult:\n{step['result']}\n</step {number}>")
    task = LAST_TASK if step_no == MAX_STEPS else TASK
    parts.append(task.replace("{step}", str(step_no)).replace("{max}", str(MAX_STEPS)))
    return "\n\n".join(parts)


def pages_seen(pages, tool, arg, result):
    # Which pages' own text did this result show the model? read_page: that page.
    # backlinks and search: every page a line came from. Seeing a page's index line doesn't count.
    if tool == "read_page":
        title = find_title(pages, arg)
        return {title} if title else set()
    if tool in ("backlinks", "search"):
        return set(LINE_FROM.findall(result))
    return set()


def run_tool(pages, data):
    # One step from a reply that isn't an answer: run the tool, or say what was wrong with the reply.
    why = str(data.get("why", ""))
    tool = data.get("tool")
    arg = str(data.get("arg", ""))
    if tool not in TOOLS:
        return {"why": why, "call": f"{tool}(\"{arg}\")", "result": "error: unknown tool; use read_page, backlinks or search",
                "seen": set()}
    result = TOOLS[tool](pages, arg)
    return {"why": why, "call": f'{tool}("{arg}")', "result": result, "seen": pages_seen(pages, tool, arg, result)}


def ask_brain(question, label="", wiki=WIKI):
    # Returns {"question", "answer" (None if it hit the step cap), "sources", "unknown_sources", "unopened_sources",
    #          "steps", "calls", "prompt_chars", "trace"}
    # wiki: today's wiki/ unless told otherwise. The rules (ASK.md) are always today's.
    rules = (ROOT / "ASK.md").read_text(encoding="utf-8")
    index_text = (wiki / "index.md").read_text(encoding="utf-8")
    pages = load_pages(wiki)
    trace_dir = TRACES / (time.strftime("%Y-%m-%d_%H-%M-%S") + (f"_{label}" if label else ""))
    trace_dir.mkdir(parents=True)

    steps = []
    answer, sources = None, []
    prompt_chars = 0                      # everything sent, all steps together: a rough measure of cost
    for step_no in range(1, MAX_STEPS + 1):
        prompt = build_prompt(rules, index_text, question, steps, step_no)
        prompt_chars += len(prompt)
        (trace_dir / f"step{step_no}_prompt.md").write_text(prompt, encoding="utf-8")
        started = time.time()
        reply = ask(prompt)
        (trace_dir / f"step{step_no}_reply.md").write_text(reply, encoding="utf-8")
        seconds = time.time() - started

        try:
            data = cut_json(reply)
        except RuntimeError as error:
            data = {"why": "", "tool": None, "arg": "", "problem": str(error)}

        if isinstance(data, dict) and "answer" in data:
            answer = str(data["answer"])
            sources = [str(source) for source in data.get("sources", [])]
            print(f"  step {step_no}: answer  ({seconds:.0f} s)")
            break
        if step_no == MAX_STEPS:
            print(f"  step {step_no}: still no answer: stopped at the step cap")
            break

        if not isinstance(data, dict):
            data = {"tool": None}
        step = run_tool(pages, data)
        if "problem" in data:
            step["result"] = f"error: {data['problem']}. Reply with one JSON object."
        steps.append(step)
        print(f"  step {step_no}: {step['call']}  ({seconds:.0f} s)")

    seen = set()                          # every page whose own text some step showed the model
    for step in steps:
        seen |= step["seen"]
    real = [source for source in sources if find_title(pages, source) is not None]
    result = {
        "question": question,
        "answer": answer,
        "sources": sources,
        "unknown_sources": [source for source in sources if find_title(pages, source) is None],
        # real pages it cited but never saw any text of: it only knew them from the index
        "unopened_sources": [source for source in real if find_title(pages, source) not in seen],
        "steps": step_no,
        "calls": [step["call"] for step in steps],
        "prompt_chars": prompt_chars,
        "trace": trace_dir.relative_to(ROOT).as_posix(),
    }
    (trace_dir / "result.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit('usage: python src/ask.py "your question"')
    print(f"asking {MODEL}: {sys.argv[1]}")
    result = ask_brain(sys.argv[1])
    print(f"\nanswer:\n{result['answer'] or '(no answer: stopped at the step cap)'}")
    print(f"\nsources: {', '.join(result['sources']) or 'none'}")
    if result["unknown_sources"]:
        print(f"not real pages: {', '.join(result['unknown_sources'])}")
    if result["unopened_sources"]:
        print(f"cited but never opened: {', '.join(result['unopened_sources'])}")
    print(f"steps: {result['steps']}   prompt chars: {result['prompt_chars']:,}   trace: {result['trace']}")


if __name__ == "__main__":
    main()
