# Findings

## Predictions (written before the run)
- Which day will the first check failure happen on, if any? - A. i read till day 9, and i dont think any failure will occur till then
- Will the 9 October correction come out right on the first try? - A. yes
- Will the brain link "R" to Ravi? - A. yes

## Problems
One line per problem. Kind: **rule** (fix BRAIN.md), **code** (fix a script) or **one-off** (just re-run).
Duplication is only noted here; it gets fixed in consolidation.

| date | page | what went wrong | kind | fix / status |
|---|---|---|---|---|
| 2026-10-01 | people/ravi.md | empty `Also called: ` line | rule | not fixed (cosmetic) |
| 2026-10-01 | trips/october-2026-trip.md | the trip title is made up by the model and never appears in the journal, so FIND can never load the trip page; `Days:` may go stale | code | watch day 2: does the model ask for it? |
| 2026-10-01 | trips/october-2026-trip.md | still repeats the bus journey, despite the new "an event lives on its day page" rule | rule | noted (duplication, for consolidation) |
| 2026-10-02 | trips/october-2026-trip.md | follow-up to the FIND line above: the model asked for the trip page in round 1 (`need`), and `Days:` was updated | — | ✅ "let the model ask" works; nothing to fix |
| 2026-10-02 | places/hampi.md (+ gokarna, hosapete, beaches, cafe) | "only planned so far, not visited" lines stayed after the visit: stale facts | rule | new BRAIN.md rule: visit status only in `## Visits`, no "so far" facts, correct stale ones like wrong facts. Reset to the prep commit, re-ran day 2: Hampi and Hosapete corrected with before: lines. Gokarna's day-1 line is left: check it gets corrected when he arrives |
| 2026-10-04 | places/sunflower-cafe.md | the 2 Oct line "⚠ The entry does not say which town it is in…" was not corrected when 4 Oct answered it (`In: [[Virupapur Gaddi]]`); a ⚠ "not known yet" is a "so far" fact too | rule | option (a), no reset: added to the "so far" rule in BRAIN.md (a ⚠ "not known" line gets corrected when a newer entry answers it). The old line gets cleaned up in consolidation |
| 2026-10-07 | places/sunflower-cafe.md | "open every day" (said by Ravi) vs "always shut on Wednesdays" (said by the ferry man) was written as a ⚠ conflict, but Raghu found it closed on a Wednesday, which proves "open every day" wrong: arguably a correction | rule (ambiguous) | noted; the same question comes back on 20 Oct (the auto fare) |
