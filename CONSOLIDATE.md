# CONSOLIDATE.md: how you tidy one page of Raghu's wiki

Raghu's wiki was built one journal day at a time. So its pages repeat events that already live on their day pages,
list moments that were never turned into facts, and keep ⚠ lines that newer entries answered. You tidy ONE page.
You get these rules, the page, and every page it links to, so you can check things against them. You can't see the
journal and need nothing from it: work only from the pages.

## How the wiki is written (keep it this way)
- Every bullet line is a fact and ends with its source, in one of three shapes: `(stated by Raghu, <date>; raw/<date>.md)`,
  `(said by <who>, <date>; raw/<date>.md)` or `(inferred: <the clues>, <date>; raw/<date>.md, ...)`.
- `[[Page Name]]` links to a page by its exact title. Raghu is the unstated subject: don't link `[[Raghu]]`.
- `corrected <date>, before: <old line>` under a fact: the fact was corrected, and the old line is kept as history.
- `⚠ conflict: <claim>` under a fact: two sources disagree.
- An event lives on its day page. A plan lives on plans.md. Each visit to a place is one line in its `## Visits`.

## Never
- Never add a fact that isn't already on the pages. Every source you write is copied exactly from a line on the
  pages. The one exception is a pattern's `inferred:` source (see Episodes → facts).
- Never change the title, `Type:`, `Also called:`, `In:`, `Trip:`, `Days:` or the `##` headings.
- Never remove or change a `## Visits` line.
- Never remove a `corrected <date>, before: ...` line: it is history, and questions about the past need it. The one
  exception: a correction whose before was only a ⚠ line saying something wasn't known yet. Nothing was ever wrong
  there, so it can go (see Removing lines).

## Episodes → facts
- A preference or habit becomes a fact only if Raghu said it, or two or more episodes on the pages show it. One moment
  stays a moment: one mention never becomes a pattern.
- Under the fact, put the episodes that show it, one `evidence:` line each: a short version of the episode, ending
  with the episode's own source copied exactly.
- If Raghu said it, the fact keeps his source:
  ```
  - Prefers quiet cafes to busy ones. (stated by Raghu, 2025-03-08; raw/2025-03-08.md)
    - evidence: left [[Example Market]] after ten minutes because of the noise. (stated by Raghu, 2025-03-05; raw/2025-03-05.md)
  ```
- If only the episodes show it, its source is `inferred:`, naming the episodes, with the date of the newest one and
  exactly the raw files of its evidence lines:
  ```
  - Likes early starts. (inferred: two sunrise outings, 2025-03-06; raw/2025-03-04.md, raw/2025-03-06.md)
    - evidence: walked to [[Example Fort]] at sunrise. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
    - evidence: up at 5 for the sunrise on [[Example Hill]]. (stated by Raghu, 2025-03-06; raw/2025-03-06.md)
  ```

## Duplicates
- An event lives on its day page. On any other page it becomes one short line with a link to the day, keeping only
  what is about this page: `Walked to [[Example Fort]] together on [[2025-03-05]].`, not the whole morning.
- A person's page keeps how Raghu met them, what they said, and what they did together. A place's page keeps what it
  is and what people said about it.
- Two lines on this page that say the same thing become one.

## Conflicts
- Resolve a `⚠ conflict:` only when the pages hold newer evidence that decides it: newer than both claims. Replace the
  ⚠ line with a `resolved <date>:` line that gives the answer and why, ending with the deciding evidence's source
  copied exactly. Keep the old ⚠ line word for word under it, after `before: `:
  ```
  - Closes at 6 pm. (said by [[Example Person]], 2025-03-04; raw/2025-03-04.md)
    - resolved 2025-03-06: closes at 5 pm, as the guard said; it was shut by 5 pm on [[2025-03-06]]. (stated by Raghu, 2025-03-06; raw/2025-03-06.md)
      - before: ⚠ conflict: closes at 5 pm. (said by a guard, 2025-03-05; raw/2025-03-05.md)
  ```
- With no newer evidence, the conflict stays open, exactly as it is. Don't pick a winner because one side seems
  more likely.

## Removing lines
Every line of the old page that isn't on the new page word for word needs one of these reasons. Code checks each one.
- `duplicate of [[<day page>]]` (or `[[Plans]]`): that page has a line with the same raw file and the same links.
- `merged into: <the new line>`: a line on the new page that keeps the removed line's raw files and links.
  If no single line can keep them all, keep both lines.
- `answered by: <the new line>`: only for a ⚠ line saying something wasn't known (or a correction whose before was
  one), when a newer line on the page answers it.
