# Findings

What I built, what broke, and what the numbers say. Full working notes: `findings_full.md`.

**The setup:** an LLM wiki for a fictional traveller, built from an 18-day journal (1,228 words) with traps planted
in it: a correction three days later, an unexplained nickname ("R"), two people disagreeing, plans that fell through.
One git commit per ingested day. Model: Claude Opus via `claude -p` (see `src/llm.py`).

## The result

| | brain | baseline (whole journal in one prompt) |
|---|---|---|
| average mark /22 (3 runs) | 18.7 | **20.0** |
| run-to-run spread | 2 | **0** |
| prompt chars per question | 22,483 (about 3 calls) | **7,718** (1 call) |
| time travel /4 | **4** | n/a |
| fact lines not supported by the journal | **1 of 265** | n/a |

**At this size, the baseline wins.** The whole journal is about as big as the rules plus index the brain sends on
every step. Not tested: a journal too big for one prompt, which is where the brain should earn its cost.

## 1. Ingest (18 days)

- No code check failed on any day. The 9 October correction (the 6 October sunset was with Divya, not Meera) was
  applied across 4 pages first time, with the old version kept. "R" was linked to Ravi as an **inferred** fact,
  with its clues written down.
- Rule problems found, each fixed in BRAIN.md:
  - "only planned so far" lines went stale after the visit → visit status lives only in `## Visits`
  - a ⚠ "not known yet" line wasn't updated when a later day answered it → it is a "so far" fact too
- Rule problems left open:
  - a trek cancelled for rain was marked "dropped", then "done": the status words were never defined
  - Gokarna's `## Visits` stayed empty while Raghu stayed there for a week
  - conflict or correction when Raghu's own experience settles a claim (Sunflower Cafe's opening days)
- Duplication: the wiki grew to about 6× the journal's size.

## 2. Asking: what the index should be

| index | model calls (11 Qs) | cited but never opened | Q4 "places visited more than once" |
|---|---|---|---|
| v1: written by the model (summaries) | 21 | **29 of 45** | 1 step, from the index alone |
| v2: titles only | 35 | 0 of 42 | 8 steps (hit the cap), 98k chars |
| v3: built by code (Visits, open ⚠, Linked from) | 31 | 8 of 39, all code-made counts | 2 steps, 13.5k chars |

- **A model-written index becomes an unsourced copy of the brain.** v1's answers looked fully sourced, but most
  cited pages were never read.
- **The model stops when what it has *looks* complete.** With titles only, a search that needed every word in one
  line returned a clean partial result, and the model stopped there; a 30-line cap hid results and it spent three
  steps guessing at them.
- **Let the model write meaning; let code write anything that can be counted.**

## 3. Consolidation

- 31 pages, one commit each, no check failed. Fact lines went **269 → 265**; 25 pages came back unchanged.
- It resolved the one conflict the evidence had settled (Sunflower Cafe: the owner confirmed Wednesdays) and left
  Meera's job open, since nobody new had said anything.
- **Why so little changed:** a line could cite only one day, so episodes from different days could never merge into
  one fact. The safety rule blocked the job. When unsure, it did nothing, which is the right failure.
- The checks work at file level, not fact level: one merge gave the wrong reason ("merged into" instead of
  "duplicate of") and still passed.
- Measured separately (new index on the old pages, then on the consolidated pages): the index fixed Q4;
  consolidation barely changed the answers.

## 4. Tests

- **Page judge:** round 1 flagged 15 of 265 lines. A check of 10 lines disagreed with it on 4: most flags were the
  judge not knowing the source format, or true details pinned down from another day. Round 2 (rules explained, the
  whole journal shown) flagged 1, a real wrong source (Hampi's "first planned stop" cites 10-02; it's in 10-01).
  Round 2 may be too lenient: it was never tested on planted errors.
- **Answer marks:** where each side lost:
  - **brain, Q1, all 3 runs:** Divya's page still says she was first met on 8 October. The 9 October correction
    added the sunset but didn't revise "first met". **Every line is true; the page as a whole is out of date.**
    Per-line checks can't see this.
  - **brain, Q4, one run:** the code-built index counts the "found it closed" day as a visit (a bug in
    `build_index.py`).
  - **baseline, Q10, all 3 runs:** it won't say that "R" is Ravi. The brain decided once and reused it.
  - Both handled the Q11 sunset trap (6 of 6). Both missed Ravi's recommendation in Q2.
  - The two brain problems were found by marking against the key, so they were **not fixed**: fixing them would tune
    the brain to the test.
- **Time travel, 4 of 4:** asked from the commit after day 8, it said Meera; after day 9, Divya (corrected); after
  day 10, the train was booked but nothing was known yet. It never leaked the future.
- **Who checked the judges:** Claude (the coding agent) marked the check samples, not a human. The judge checks
  above are a model checking a model.

## Lessons

1. **Small data: just paste it.** A brain adds steps, and every step is a place to go wrong.
2. **Corrections have ripple effects.** Fixing one fact can make a related fact stale, and line-by-line checks
   won't notice.
3. **An unchecked judge is just another unchecked model.** Round 1 would have reported 15 errors; there was 1.
4. **Every safety check also limits what the model can do.** Too tight, and consolidation can't consolidate.
5. **Tools shape what the model believes is complete.** A clean partial result is worse than an error.
6. **One run proves nothing.** The tool loop added run-to-run variance (spread 2 vs 0).
7. **What only the brain gives you:** answers as of any past day, decisions made once and reused, and every fact
   traceable to its source.
