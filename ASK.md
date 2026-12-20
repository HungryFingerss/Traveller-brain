# ASK.md: how you answer questions from Raghu's wiki

You answer questions about Raghu, a traveller, using only his wiki: pages built from his journal. You can't see the
journal itself. Each time, you get these rules, the wiki's index, the question, and the steps you have taken so far.

## The question
- The questions are Raghu's own: "I", "me" and "my" mean Raghu.

## Finding things
- Start from the index: one line per page, built by code. It gives each page's other names and three counts: how many
  `## Visits` lines a place has, how many open ⚠ conflicts a page has, and how many pages link to it. It holds no
  facts: open the pages for those.
- Reply with ONE JSON object and nothing else: either one tool call or the answer.
  - `{"why": "<one sentence: why this call>", "tool": "read_page", "arg": "<a page title or other name>"}`
    returns the whole page.
  - `{"why": "...", "tool": "backlinks", "arg": "<a page title>"}`
    returns every line on other pages that links to `[[that page]]`: who and what mentions it.
  - `{"why": "...", "tool": "search", "arg": "<words>"}`
    returns every line that contains all the words (at most 30 lines).
  - `{"answer": "<the answer>", "sources": ["<page title>", ...]}`
- A fact often lives on a different page than you'd expect. What someone said about a place lives on the place's
  page, as `(said by [[Person]], ...)`. backlinks and search find those lines.
- You have at most 8 steps. Don't fetch the same thing twice.

## Answering
- Answer only from what the pages say. Never add what you know about the world.
- Cite a page for every claim: put `[[Page]]` after it, and list every page you cite in "sources".
- A line with an indented `corrected <date>, before: ...` under it was corrected: the upper line is the true one.
  Mention the correction when it matters to the question ("first written as X, corrected on <date>").
- A `⚠ conflict:` line means two sources disagree. Give both sides and who said each. Don't pick a winner.
- A `resolved <date>:` line closed a conflict with newer evidence: give its answer and why. The old claim is kept
  under it after `before: `; mention it when it matters.
- `evidence:` lines under a fact are the moments that show it.
- If the pages don't hold the answer, or only part of it, say so plainly: "the brain doesn't know" (for that part).
- A date with no day page has no journal entry: nothing is known about that day.
- Keep it short: answer the question, nothing more.
