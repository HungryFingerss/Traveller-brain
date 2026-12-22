# Traveller Brain

An LLM "second brain" (a Karpathy-style LLM wiki) for Raghu, a fictional traveller, built from his journal one day
at a time. It's a learning project, written to understand:
- wiki pages and the links between them
- the four kinds of memory
- how a brain is asked questions
- how it changes over time

The code is small, plain, standard-library Python, with no agent frameworks. The model is Claude (Opus), called
through the Claude Code CLI.

## The idea

- **The journal is the truth.** `raw/` holds 18 days, 2026-10-01 to 2026-10-20 (there are no entries for 11 and 17
  October). It is never edited, even where it's wrong.
- **The model writes the wiki, and code checks it.** The model proposes pages: people, places, days, trips, plans,
  and Raghu himself. Every fact ends with its source, for example `(stated by Raghu, 2026-10-05; raw/2026-10-05.md)`.
  Code checks every proposal before anything is written: "the model proposes, code decides".
- **Git is the memory over time.** Every ingest and every consolidation is one commit, so any old version of the
  brain can be asked a question again.

## Folder layout

```
raw/              Raghu's journal, one file per day: the truth, never edited
wiki/             the brain: people/, places/, days/, trips/, plans.md, raghu.md, index.md, log.md
BRAIN.md          the rules the model follows when it ingests a day
ASK.md            the rules the model follows when it answers a question
CONSOLIDATE.md    the rules the model follows when it tidies a page
src/              the scripts (below)
results/          answers, marks and test results
tests/answers.md  the answer key for the 11 questions, read only by src/mark_answers.py
```

## How it works

**Ingest** (`src/ingest.py`, `src/ingest_all.py`): one journal day becomes changed pages, in five steps:
1. READ: `BRAIN.md`, the index and the new day.
2. FIND: code picks the pages the day touches, by their names and "Also called" names.
3. PROPOSE: the model returns the full new pages as JSON. It may ask to see up to 2 more pages first.
4. CHECK: code runs the ingest checks (`src/checks.py`):
   - (a) paths stay inside `wiki/`
   - (b) every fact has a source
   - (c) every link has a page
   - (d) nothing is deleted silently
   - (e) there is a log line
   - (f) only pages the model was shown are changed
5. APPLY: write the pages, rebuild the index, commit.

**Index** (`src/build_index.py`): built by code after every change, never by the model. It has one line per page,
with its other names and three counts: Visits, open ⚠ conflicts, and links from other pages.

**Asking** (`src/ask.py`, `src/ask_all.py`): a read-only tool loop of at most 8 steps, with three tools:
`read_page`, `backlinks` and `search` (`src/tools.py`). The model starts from the index, opens pages, and answers
with its sources, or says what the brain doesn't know.

**Consolidation** (`src/consolidate.py`): the model tidies one page at a time:
- moments become lasting facts, with their evidence
- duplicates are merged
- conflicts that newer evidence answered are resolved

Code checks that the tidy loses nothing (checks g to k):
- (g) no evidence lost
- (h) no new facts
- (i) history kept
- (j) conflicts close only when resolved
- (k) the page frame is kept

**Every model call** runs `claude -p` from an empty temporary folder, with no tools, no MCP servers and nothing
saved (`src/llm.py`). The model sees only the prompt it is sent.

## Testing (mini plan 6)

| test | script | what it catches |
|---|---|---|
| A. pages vs raw | `src/judge_pages.py` | a fact the journal doesn't say: invented, distorted, or with the wrong source |
| B. answers vs key | `src/mark_answers.py` | wrong, partial or trap-fallen answers: 11 questions, 3 runs, a blind judge |
| C. baseline | `src/baseline.py` | "the brain is just overhead": the whole journal in one prompt, no wiki |
| D. time travel | `src/time_travel.py` | answering with knowledge it didn't have yet: old commits, asked again |

Each judge was checked by hand against a sample, before its numbers were trusted.

| | brain | baseline |
|---|---|---|
| average mark /22 (3 runs) | 18.7 | 20.0 |
| run-to-run spread | 2 | 0 |
| prompt chars per question | 22,483 | 7,718 |
| time travel /4 | 4 | n/a |
| page lines the judge flagged | 1 of 265 | n/a |

The journal is only 1,228 words, which fits easily in one prompt, so the baseline wins at this size. The brain's
strengths are sourced pages, time travel, and a cost that grows with the index rather than the journal. Those show
on specific questions or at a larger scale. The details are in `results/`.

## Running it

You need Python 3.10 or newer, git, and the Claude Code CLI (`claude`), logged in.

```
python src/ingest.py 2026-10-01 --dry-run     # one day: show the proposal and the checks, write nothing
python src/ingest_all.py                      # every day not ingested yet, one commit each
python src/ask.py "How do I know Meera?"      # ask one question
python src/ask_all.py v4_run1                 # all 11 questions -> results/answers_v4_run1.md
python src/consolidate.py --all               # tidy every page, one commit each
python src/judge_pages.py                     # test A -> results/pages_judged.md
python src/baseline.py run1                   # test C -> results/baseline_run1.md
python src/mark_answers.py                    # test B -> results/marks.md
python src/time_travel.py                     # test D -> results/time_travel.md
python src/checks.py                          # the checks' own self-test, no model
```

The tag `before-consolidation` marks the wiki as it was before consolidation.
