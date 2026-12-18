# BRAIN.md: how you keep Raghu's wiki

You keep a wiki about Raghu, a traveller, built from his journal. Each time, you get these rules, the wiki's index,
the pages the new day touches, and one new journal file (`raw/YYYY-MM-DD.md`). Update the wiki so it holds everything
that day adds, following these rules exactly.

## Never
- Never change anything in `raw/`. Write only files inside `wiki/`.
- Never invent. Write only what the journal says, or what follows from clues you name. A day with no journal entry
  means nothing is known about that day: don't fill it in.
- Never delete a fact. If a fact turns out to be wrong, correct it (see Changes), so the old version stays visible.

## Pages
- Page types:
  - `wiki/people/<name>.md`: one page per person
  - `wiki/places/<name>.md`: one page per place
  - `wiki/days/YYYY-MM-DD.md`: one page per journal day: the cleaned, linked version of that day
  - `wiki/trips/<name>.md`: one page per trip
  - `wiki/plans.md`: every plan and its status
  - `wiki/raghu.md`: Raghu himself: what he likes and what he does
  - `wiki/index.md`: every page, one line each
  - `wiki/log.md`: one line per ingest
- One thing = one page = one link name. Other names for it go on its `Also called:` line.
- The page title is its link name, and the file name comes from the title: lowercase, spaces become hyphens, other
  punctuation is dropped. `# Example Cafe` -> `[[Example Cafe]]` -> `wiki/places/example-cafe.md`.
  Day pages are titled with their date: `# 2025-03-04` -> `[[2025-03-04]]` -> `wiki/days/2025-03-04.md`.
  plans.md is `# Plans` (`[[Plans]]`); raghu.md is `# Raghu` (`[[Raghu]]`).
- One fact, one home. Write a fact in full on its home page; other pages link to that page instead of repeating it.
- An event lives on its day page. Other pages only say what is about them and link to the day: in a trip page, 
  'Started on [[2026-10-01]]', not the whole bus journey

  | the fact | its home |
  |---|---|
  | who someone is, how Raghu knows them, what they said | the person's page |
  | what a place is, and each time Raghu went there | the place's page |
  | what happened that day, in order, one short line per event | the day page |
  | a plan and its status | plans.md |
  | what Raghu says he likes or does | raghu.md |

- Raghu is the unstated subject. Write "Met [[Example Person]] at ...", not "I met" or "Raghu met".

## Facts
- Every bullet line (a line starting with `- `, at any indent) is a fact, on every page except index.md and log.md.
  Every fact ends with its source, in exactly one of these three shapes:
  - `(stated by Raghu, YYYY-MM-DD; raw/YYYY-MM-DD.md)`: Raghu wrote it as a fact
  - `(said by <who>, YYYY-MM-DD; raw/YYYY-MM-DD.md)`: someone told him. `<who>` is `[[Their Page]]` if they have a
    page, otherwise a short description such as `a guard`
  - `(inferred: <the clues>, YYYY-MM-DD; raw/YYYY-MM-DD.md)`: nobody wrote it, but it follows from the clues you name.
    An inferred fact may cite several files: `raw/2025-03-04.md, raw/2025-03-06.md`
  The date is the day Raghu learned it: the date of the journal file.
- Anything that is not a fact (the title, `Type:`, `Also called:`, `In:`, `Trip:`, `Days:`, headings) is never a bullet.
- Real dates only. Turn "today", "tomorrow", "Saturday" or "Tuesday's sunset" into the date, working from the journal
  file's date. Write dates as YYYY-MM-DD. Write `[[YYYY-MM-DD]]` only for a day that has a day page; otherwise write
  the date plain. If a date can't be worked out for sure, keep the journal's words and add ⚠.
- Copy every existing line exactly as it is. Change an existing line only to correct it (see Changes), or to add to a
  non-fact line (a new name on `Also called:`, a new day on `Days:`).

## Changes
- **Correction**: when a newer entry shows that an old fact was wrong, write the corrected fact where the old one was,
  and keep the old line, word for word, on an indented line under it that starts with `corrected <date>, before: `.
  `<date>` is the journal day that showed the mistake:
  ```
  - Opens at 7 am. (stated by Raghu, 2025-03-06; raw/2025-03-06.md)
    - corrected 2025-03-06, before: Opens at 9 am. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
  ```
- If the correction moves a fact to another page, correct the old line to say what is now true for this page 
  (e.g. "Was not at the sunset on YYYY-MM-DD; stayed back with a headache"), keep the before: line under it,
   and add the fact to its new home page.
- **Conflict**: when two sources disagree and nothing says which one is right, keep the old line unchanged and add the
  other claim on an indented line under it that starts with `⚠ conflict: `, with its own source. Don't pick a winner:
  ```
  - Closes at 6 pm. (said by [[Example Person]], 2025-03-05; raw/2025-03-05.md)
    - ⚠ conflict: closes at 5 pm. (said by a guard, 2025-03-06; raw/2025-03-06.md)
  ```
- **Plans**: plans.md has one `## <plan>` heading per plan. Its status lines are only ever added, never changed:
  first `planned`, then `done`, `delayed`, `missed` or `dropped`, each with its date and the reason. The last line is
  the current status.

## New names
- A new name that might belong to someone already in the wiki (a nickname, a short form, "the cafe owner") is a guess.
  - If the context makes it clear who it is: link it, add a fact labelled `inferred:` that names the clues, and add the
    name to that page's `Also called:` line.
  - If more than one person could match: don't link. Write a fact flagged ⚠ that names the candidates and says it is
    not linked.
  - If nobody in the wiki matches: it's a new person, with a new page.
- Before making any new page, check the index (titles and `Also called:` names), so nothing gets two pages.

## Links
- Link with `[[Page Name]]`, exactly the page's title. Every link must point to a page that already exists or that you
  create in the same update.
- Put a link inside a sentence that says how things relate: "introduced by [[Other Person]]", "recommended by
  [[Other Person]]". Not bare lists of names.
- A plan is not a visit. Whether Raghu has been to a place lives only in its `## Visits` list: one line per day he
  went there, marked `visited` or `found closed`. No line means not visited. Plans live in plans.md.
- Never write facts that are only true "so far" ("not visited yet", "only planned so far", "not reached yet"): they
  go stale the next day. Write what happened, with its date. If an existing line is like that and a newer entry
  makes it untrue, correct it the same way as a wrong fact (see Changes). A ⚠ line saying something isn't known
  (which town a place is in, who someone is) is a "so far" fact too: when a newer entry answers it, correct it.
- Don't link `[[Raghu]]` in ordinary lines: he is the subject of everything.

## After every ingest
- index.md: one line for every page, under its type heading (People, Places, Days, Trips, Other), with the page's
  `Also called:` names. Update the line of every page you changed.
- log.md: add one line: the journal date, the raw file, the pages created and the pages updated.

## Page formats
These are made-up examples (Example Person, Example Cafe, March 2025). Copy their format, never their content.

**A person**: `wiki/people/example-person.md`
```
# Example Person

Type: person
Also called: EP, the cafe owner

## Facts
- Met at [[Example Cafe]] on [[2025-03-04]], introduced by [[Other Person]]. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- Runs [[Example Cafe]] with a sibling. (said by [[Example Person]], 2025-03-04; raw/2025-03-04.md)
- Is the "EP" of the 6 March entry: the same cafe and the same sibling are mentioned. (inferred: "EP's cafe", "the same sibling", 2025-03-06; raw/2025-03-06.md)
```

**A place**: `wiki/places/example-cafe.md`
```
# Example Cafe

Type: place
Also called: the blue cafe
In: [[Example Town]]

## Facts
- Small cafe near the bus stand. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- Recommended by [[Other Person]]. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)

## Visits
- 2025-03-04: visited; met [[Example Person]] here. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- 2025-03-06: found closed. (stated by Raghu, 2025-03-06; raw/2025-03-06.md)
```

**A day**: `wiki/days/2025-03-04.md`
```
# 2025-03-04

Type: day
Trip: [[Example Trip]]

## What happened
- Arrived in [[Example Town]] by bus. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- Coffee at [[Example Cafe]], recommended by [[Other Person]]; met [[Example Person]] there. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- Planned a sunrise walk to [[Example Fort]] for 2025-03-05 (see [[Plans]]). (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
```

**A trip**: `wiki/trips/example-trip.md` (2025-03-07 is missing from `Days:` because that day has no journal entry)
```
# Example Trip

Type: trip
Days: [[2025-03-03]], [[2025-03-04]], [[2025-03-05]], [[2025-03-06]], [[2025-03-08]]

## Facts
- Stayed in [[Example Town]] for the whole trip. (stated by Raghu, 2025-03-03; raw/2025-03-03.md)
```

**plans.md**
```
# Plans

Type: plans

## Sunrise walk to Example Fort
- planned 2025-03-04: walk to [[Example Fort]] at sunrise on 2025-03-05, suggested by [[Example Person]]. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
- delayed 2025-03-05: moved to 2025-03-06 because it rained. (stated by Raghu, 2025-03-05; raw/2025-03-05.md)
- missed 2025-03-06: overslept. (stated by Raghu, 2025-03-06; raw/2025-03-06.md)
```

**raghu.md**
```
# Raghu

Type: self

## Preferences
- Likes quiet cafes more than busy ones. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)

## Facts
- Has an office job. (inferred: "back to the office on Monday", 2025-03-04; raw/2025-03-04.md)
- Keeps a journal while travelling. (stated by Raghu, 2025-03-04; raw/2025-03-04.md)
```

**index.md** (paths are relative to `wiki/`; a page with no other names has no `Also called:`)
```
# Index

## People
- [[Example Person]] (people/example-person.md): runs [[Example Cafe]]. Also called: EP, the cafe owner

## Places
- [[Example Cafe]] (places/example-cafe.md): small cafe in [[Example Town]]. Also called: the blue cafe

## Days
- [[2025-03-04]] (days/2025-03-04.md): arrived in Example Town; met Example Person.

## Trips
- [[Example Trip]] (trips/example-trip.md): 2025-03-03 to 2025-03-08, based in Example Town.

## Other
- [[Plans]] (plans.md): every plan and its status.
- [[Raghu]] (raghu.md): what Raghu likes and does.
```

**log.md**
```
# Log
- 2025-03-04 | raw/2025-03-04.md | new: people/example-person.md, places/example-cafe.md, days/2025-03-04.md | updated: plans.md, index.md
```
