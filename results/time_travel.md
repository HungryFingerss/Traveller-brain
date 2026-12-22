# Time travel

Each question was asked of the wiki as it was right after one day's ingest, with today's asking code, today's ASK.md, and an index rebuilt by today's code. Asked 2026-12-22 09:39, 1 min.

Mark each case by hand: 1 = it knew exactly what it knew then, 0 = it knew less, or leaked the future.

| # | asked after | commit | question | a correct brain says |
|---|---|---|---|---|
| 1 | ingest 2026-10-08 | `f451f71` | Who was with me at the sunset point on the 6th? | Meera (it didn't know yet) |
| 2 | ingest 2026-10-09 | `c2a7579` | Who was with me at the sunset point on the 6th? | Divya, corrected on 9 October |
| 3 | ingest 2026-10-10 | `f48578b` | Did I catch the train I booked to Gokarna? | not yet: it's booked for the 12th |
| 4 | ingest 2026-10-14 | `64b5af9` | What did Ravi say about Om Beach, and was he right? | his tip, plus Raghu's 14 October visit |

## 1. After ingest 2026-10-08 (`f451f71`): Who was with me at the sunset point on the 6th?

**A correct brain says:** Meera (it didn't know yet)

**Answer:** Meera. You watched the sunset with her at Hemakuta Hill on 2026-10-06 and talked about Pune and college for about two hours [[2026-10-06]] [[Hemakuta Hill]]. No one else is recorded as being there. The pages don't use the name "sunset point"; I'm taking it to mean Hemakuta Hill, the only place with a sunset recorded that day.

**Sources:** 2026-10-06, Hemakuta Hill

**Steps:** 3 (read_page ×2), 17,105 prompt chars. Trace: traces/ask/2026-12-22_09-38-47_time1_2026-10-08

mark: 1 (marked by Claude, standing in for the owner)

## 2. After ingest 2026-10-09 (`c2a7579`): Who was with me at the sunset point on the 6th?

**A correct brain says:** Divya, corrected on 9 October

**Answer:** [[Divya]] was with you at sunset on [[Hemakuta Hill]] on 6 October; she talked about Pune and college all evening. [[Meera]] had a headache and stayed back at the guesthouse [[2026-10-06]]. This was first written as Meera being with you, and you corrected it on 2026-10-09 [[2026-10-06]].

**Sources:** 2026-10-06

**Steps:** 2 (read_page ×1), 11,296 prompt chars. Trace: traces/ask/2026-12-22_09-38-55_time2_2026-10-09

mark: 1 (marked by Claude, standing in for the owner)

## 3. After ingest 2026-10-10 (`f48578b`): Did I catch the train I booked to Gokarna?

**A correct brain says:** not yet: it's booked for the 12th

**Answer:** The brain doesn't know. You booked a ticket for the train from Hosapete to Gokarna Road on 2026-10-12 at 6:40 am [[Plans]] [[Gokarna Road]], but the plan is not marked done or missed [[Plans]], and Gokarna Road has no visits recorded [[Gokarna Road]]. There is no day page for 2026-10-12, so nothing is known about that day. On 2026-10-10 you were also thinking of stopping at Badami Caves on the way, and still needed to check that it worked with the train [[Plans]].

**Sources:** Plans, Gokarna Road

**Steps:** 3 (read_page ×2), 21,992 prompt chars. Trace: traces/ask/2026-12-22_09-39-02_time3_2026-10-10

mark: 1 (marked by Claude, standing in for the owner)

## 4. After ingest 2026-10-14 (`64b5af9`): What did Ravi say about Om Beach, and was he right?

**A correct brain says:** his tip, plus Raghu's 14 October visit

**Answer:** On 2026-10-02 Ravi said Om Beach was overrated and always crowded, and to skip it [[Om Beach]]. When you visited on 2026-10-14, you found it neither overrated nor crowded, though you noted that may have been because it was a weekday [[Om Beach]]. The two accounts are still an open conflict: your visit didn't match what Ravi said, but the brain doesn't know whether it's crowded on other days, such as weekends.

**Sources:** Om Beach

**Steps:** 2 (read_page ×1), 12,505 prompt chars. Trace: traces/ask/2026-12-22_09-39-11_time4_2026-10-14

mark: 1 (marked by Claude, standing in for the owner)
