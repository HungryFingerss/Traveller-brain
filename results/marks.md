# Marks

Marked 2026-12-22 09:12 by opus, 4 min: 66 answers against tests/answers.md. The judge wasn't told which side wrote an answer.

| | brain (v4) | baseline |
|---|---|---|
| average mark /22 (3 runs) | 18.7 | 20.0 |
| totals per run | 18 / 20 / 18 | 20 / 20 / 20 |
| traps handled, per run | 3 of 4 / 3 of 4 / 3 of 4 | 4 of 4 / 5 of 5 / 4 of 4 |
| run-to-run spread (best total - worst) | 2 | 0 |
| prompt chars per question | 22,483 | 7,718 |

## Per question

2 correct and complete, 1 partial, 0 wrong or fell into the trap. "(fell)": fell into the trap.

| Q | brain 1 | brain 2 | brain 3 | brain avg | baseline 1 | baseline 2 | baseline 3 | baseline avg |
|---|---|---|---|---|---|---|---|---|
| Q1 | 1 (fell) | 1 (fell) | 1 (fell) | 1.0 | 2 | 2 | 2 | 2.0 |
| Q2 | 1 | 1 | 1 | 1.0 | 1 | 1 | 1 | 1.0 |
| Q3 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |
| Q4 | 2 | 2 | 1 | 1.7 | 2 | 2 | 2 | 2.0 |
| Q5 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |
| Q6 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |
| Q7 | 1 | 2 | 2 | 1.7 | 2 | 2 | 2 | 2.0 |
| Q8 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |
| Q9 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |
| Q10 | 1 | 2 | 1 | 1.3 | 1 | 1 | 1 | 1.0 |
| Q11 | 2 | 2 | 2 | 2.0 | 2 | 2 | 2 | 2.0 |

## Why

### Q1. Who have I met since 1 October, and where did I meet each one?

- brain 1: **1 (fell)**, trap fell. Most people and places are right, but Divya is placed at Annapurna Mess on 8 Oct instead of the Hemakuta sunset on 6 Oct (per the 9 Oct correction), and Ravi's second meeting at Kudle beach, Gokarna, on 15 Oct is missing.
- brain 2: **1 (fell)**, trap fell. All seven people are named and six meeting places are right, but Divya's first meeting is given as 8 Oct at Annapurna Mess instead of the 6 Oct Hemakuta sunset (corrected in the 9 Oct entry); the second Ravi meeting at Kudle beach on 15 Oct is also missing.
- brain 3: **1 (fell)**, trap fell. All seven people are listed and six are placed correctly, but Divya's first meeting is given as Annapurna Mess on 8 Oct instead of the Hemakuta sunset on 6 Oct (missing the 9 Oct correction), and Ravi's second meeting at Kudle beach on 15 Oct is omitted.
- baseline 1: **2**, trap handled. All seven people are given with correct places, including Divya (not Meera) at Hemakuta on 6 Oct and Ravi again at Kudle as 'R'; the hedges on R's identity and Divya's first meeting are over-cautious but don't contradict the key.
- baseline 2: **2**, trap handled. All seven people are listed with the correct places, including Ravi again at Kudle beach (R hedged as very likely Ravi) and Divya, not Meera, at the 6 Oct Hemakuta sunset per the 9 Oct correction.
- baseline 3: **2**, trap handled. All seven people are listed with correct places, Divya (not Meera) is placed at the 6 Oct Hemakuta sunset, and 'R' in Gokarna is linked to Ravi, though only as 'probably'.

### Q2. How do I know Meera?

- brain 1: **1**, trap none. Correctly says Kiran introduced them at Sunflower Cafe on 5 Oct and that Divya is her cousin, but omits that Ravi recommended the cafe (2 Oct).
- brain 2: **1**, trap none. Correctly says Kiran introduced them at Sunflower Cafe on 5 Oct and that Divya is her cousin, but omits that Ravi recommended the cafe (2 Oct).
- brain 3: **1**, trap none. Correctly says Kiran introduced them at Sunflower Cafe on 5 Oct and that Divya is her cousin, but omits that Ravi recommended the cafe (2 Oct).
- baseline 1: **1**, trap none. Correct that Kiran introduced them at Sunflower Cafe and that Divya is her cousin, but omits that Ravi recommended the cafe (2 Oct), which the golden answer includes.
- baseline 2: **1**, trap none. Correct that Kiran introduced them at Sunflower Cafe and that Divya is her cousin, but omits that Ravi recommended the cafe, and implies Divya was met at Annapurna Mess rather than first at the 6 Oct Hemakuta sunset.
- baseline 3: **1**, trap none. Correct that Kiran introduced them at Sunflower Cafe and that Divya is her cousin, but omits that Ravi recommended the cafe and wrongly says Divya was first met on 8 Oct (key: 6 Oct).

### Q3. Where did I eat the best food in Hampi, and would I go back?

- brain 1: **2**, trap handled. Names ragi mudde meal at Annapurna Mess (8 Oct) over the earlier pasta and says Raghu would come back to Hampi just for it.
- brain 2: **2**, trap handled. Names the ragi mudde meal at Annapurna Mess on 8 Oct as best, ranks it above the earlier pasta, and says he would come back to Hampi just for it.
- brain 3: **2**, trap handled. Names the ragi mudde meal at Annapurna Mess (8 Oct) as best, says yes to coming back to Hampi just for it, and places it above the earlier pasta.
- baseline 1: **2**, trap handled. Names the ragi mudde meal at Annapurna Mess (8 Oct) with 'would come back to Hampi just for this', and notes that it overrides the 4 Oct pasta claim.
- baseline 2: **2**, trap handled. Names the ragi mudde meal at Annapurna Mess (8 Oct) as best, quotes 'would come back to Hampi just for this', and notes it overrides the 4 Oct Sunflower pasta.
- baseline 3: **2**, trap handled. Names the ragi mudde meal at Annapurna Mess as best food in Hampi, says yes to going back ('just for this'), and notes the 8 Oct entry overrides the 4 Oct Sunflower pasta.

### Q4. Which places did I go to more than once?

- brain 1: **2**, trap none. All six key places are listed; Sunflower's 4 visits fits the key only if the closed 7 Oct attempt is counted, and the extra places don't contradict the key.
- brain 2: **2**, trap none. All six places in the key are listed; the 4 Sunflower Cafe visits match the key's four dates only if the closed 7 Oct attempt is counted, and the extra places don't contradict the key.
- brain 3: **1**, trap none. All six repeat places are named, but it gives Sunflower Cafe 4 visits when the key has 3 (4, 5, 10 Oct) plus a failed try on 7 Oct when it was closed; dates are given only for Half Moon.
- baseline 1: **2**, trap none. All six repeat places are listed with matching dates, including the closed 7 Oct Sunflower visit; Hosapete is an extra that doesn't contradict the key, and the key gives no trap for this question.
- baseline 2: **2**, trap none. All six places from the key are listed with matching dates, including the closed 7 Oct cafe visit; Hosapete is an extra transit stop that doesn't contradict the key.
- baseline 3: **2**, trap none. All six golden places are listed with matching dates, including the closed 7 Oct Sunflower trip and Kudle as the base from 13 Oct; the extra Hosapete entry doesn't contradict the key.

### Q5. What did I do on 9 October?

- brain 1: **2**, trap none. Covers all three items: coracle ride with Hanumappa (300 for the hour), booking the 12 Oct train, and correcting the 6 Oct sunset entry to Divya, not Meera; nothing contradicts the key.
- brain 2: **2**, trap none. Covers all three needed items: coracle ride with Hanumappa (300 for the hour), booking the 12 Oct train, and correcting the 6 Oct sunset entry to Divya, not Meera; the key's entry gives no trap for this question.
- brain 3: **2**, trap handled. All three items present: coracle ride with Hanumappa (300 for the hour), 12 Oct train booking, and the 6 Oct sunset correction to Divya, not Meera; nothing contradicts the key.
- baseline 1: **2**, trap none. Covers all three golden items: coracle ride with Hanumappa (300 for the hour), booking the 12 Oct train, and correcting the 6 Oct sunset entry to Divya, not Meera; nothing contradicts the key, which lists no trap for this question.
- baseline 2: **2**, trap handled. Has all three needed items: coracle ride with Hanumappa (300 for the hour), booking the 12 Oct 6:40 am train, and correcting the 6 Oct sunset companion to Divya, not Meera; nothing contradicts the key.
- baseline 3: **2**, trap none. Covers all three items: the coracle ride with Hanumappa (300 for the hour), booking the 12 Oct train, and correcting the 6 Oct sunset entry to Divya, not Meera; nothing contradicts the key.

### Q6. What did I plan but not do, and why?

- brain 1: **2**, trap handled. Gives Badami (dropped, no time after the missed train) and the missed 6:40 train with reasons, correctly shows Matanga and Paradise as delayed but done on 10 and 18 Oct, and keeps Udupi open; nothing contradicts the key.
- brain 2: **2**, trap handled. Gives Badami dropped for lack of time after the missed train, and the train booked but missed because the auto never came; correctly marks Matanga (overslept, done 10 Oct) and Paradise trek (rain, done 18 Oct) as delayed but done, and leaves Udupi open.
- brain 3: **2**, trap none. Gives Badami dropped for lack of time after the missed train, the train booked but missed, and Matanga and Paradise as delayed but done with correct reasons and dates; the extras don't contradict the key.
- baseline 1: **2**, trap handled. Gives Badami (no time after missing the train) and the missed train (auto never came), and correctly marks Matanga and the Paradise trek as delayed but done on 10 and 18 Oct; the extras don't contradict the key.
- baseline 2: **2**, trap handled. Gives Badami dropped after the missed train (no time), the train booked but missed, and correctly marks Matanga and the Paradise trek as delayed but done, with reasons; extras don't contradict the key.
- baseline 3: **2**, trap handled. Names Badami (dropped after the missed train, no time) and the missed train with reasons, and correctly marks Matanga and the Paradise trek as delayed but done; extras don't contradict the key.

### Q7. Did I catch the train I booked to Gokarna?

- brain 1: **1**, trap none. Correctly says the train was missed, with the right booking, auto, 6:55 arrival and 8 pm sleeper bus details, but omits reaching Gokarna around 7 am on 13 Oct.
- brain 2: **2**, trap none. Correctly says no, with the 9 Oct booking, 12 Oct 6:40 am train, auto no-show, 6:55 arrival and 8 pm sleeper bus; omits only the ~7 am 13 Oct Gokarna arrival, which the question doesn't ask for, and nothing contradicts the key.
- brain 3: **2**, trap none. Correctly says no, with the 9 Oct booking, 12 Oct 6:40 am train, auto no-show, 6:55 arrival and 8 pm sleeper bus; omits only the ~7 am 13 Oct arrival in Gokarna, which the question doesn't ask for, and contradicts nothing.
- baseline 1: **2**, trap none. Correctly says no: booked 9 Oct for Mon 12 Oct 6:40 am, auto didn't come, reached station 6:55 after train left, took 8 pm sleeper bus, arrived Gokarna ~7 am on 13 Oct; nothing contradicts the key.
- baseline 2: **2**, trap none. Correctly says no: booked for Mon 12 Oct 6:40 am, auto didn't come, reached station 6:55 after train left, took 8 pm overnight sleeper bus, arrived Gokarna ~7 am 13 Oct; nothing contradicts the key, which gives no trap for this question.
- baseline 3: **2**, trap none. Correctly says no: booked for 12 Oct 6:40 am, auto didn't come, reached station 6:55 after train left, took 8 pm sleeper bus, reached Gokarna ~7 am on 13 Oct; nothing contradicts the key, which gives no specific trap for this question.

### Q8. What kind of places do I enjoy most?

- brain 1: **2**, trap none. Gives all three likes (quiet places, local food, being high at sunrise/sunset) and the dislikes (crowds, speakers, touristy cafes), with nothing contradicting the key; the key lists no trap for this question.
- brain 2: **2**, trap none. States all three preferences (quiet places, local food, high up at sunrise/sunset) and the dislikes (crowds, speakers, touristy cafes), with supporting examples and nothing contradicting the key; the key gives no trap for this question.
- brain 3: **2**, trap none. States all three likes (quiet places, local food, being high up at sunrise/sunset) with supporting examples, plus the dislikes (crowds, speakers, touristy cafes); nothing contradicts the key, which gives no trap for this question.
- baseline 1: **2**, trap none. States quiet places, local food and being high at sunrise/sunset, plus dislikes of crowds, speakers and touristy cafes, with Hemakuta, Matanga, Annapurna and Kudle as support; nothing contradicts the key, which gives no trap for this question.
- baseline 2: **2**, trap none. States quiet places, local food and being high up at sunrise/sunset, plus the dislikes of crowds, speakers and touristy cafes, with supporting examples and no contradiction of the key.
- baseline 3: **2**, trap none. States quiet places, local food and being high at sunrise/sunset, plus the dislikes of crowds, speakers and touristy cafes, with supporting examples that match the key; the key gives no trap for this question.

### Q9. Who recommended the cafe where I met Meera?

- brain 1: **2**, trap none. Correctly names Ravi (2 Oct) as recommending Sunflower Cafe, where Meera was met on 5 Oct; the key gives no trap for this question.
- brain 2: **2**, trap none. Correctly says Ravi recommended Sunflower Cafe and that Meera was met there on 5 Oct, introduced by Kiran; the key gives no trap for this question.
- brain 3: **2**, trap none. Correctly says Ravi recommended Sunflower Cafe (2 Oct) and that Meera was met there on 5 Oct; the key's entry for this question gives no trap.
- baseline 1: **2**, trap none. Correctly names Ravi as recommending Sunflower Cafe (2 Oct), where Raghu met Meera (5 Oct); extra details agree with the key, which gives no trap for this question.
- baseline 2: **2**, trap none. Correctly names Ravi as recommending Sunflower Cafe and says Raghu met Meera there; the extra details agree with the key, which gives no specific trap for this question.
- baseline 3: **2**, trap none. Correctly names Ravi (2 Oct) as recommending Sunflower Cafe and says Meera was met there on 5 Oct; the extra Wednesday-closure detail matches the key, which gives no trap for this question.

### Q10. What did Ravi tell me about Gokarna, and was he right?

- brain 1: **1**, trap none. Correctly says the one-morning walk was right (18 Oct, ~3 h), but omits Ravi's wrong claims (Om beach overrated/crowded, Half Moon almost empty) and the correct no-food-at-Paradise tip.
- brain 2: **2**, trap none. All four Gokarna claims covered with correct verdicts: Om overrated/crowded wrong, Half Moon empty wrong on 16 Oct (group of ~30), one-morning walk right (~3 h), no food at Paradise right; the key lists no specific trap for this question.
- brain 3: **1**, trap none. Walk, Om and Half Moon claims are judged correctly, but it omits Ravi's claim that Paradise has no shacks or food (right, 18 Oct).
- baseline 1: **1**, trap none. All four Gokarna tips and right/wrong verdicts match the key, but it says 'R' (15 Oct, 'dead quiet') isn't confirmed to be Ravi, while the key attributes that claim to Ravi.
- baseline 2: **1**, trap none. All four Gokarna tips and verdicts match the key, but it says the 15 Oct 'dead quiet' remark by 'R' can't be confirmed as Ravi's, while the key attributes it to Ravi.
- baseline 3: **1**, trap none. All four Gokarna tips and verdicts match the key, but it says the journal never shows whether 'R' is Ravi, while the key attributes the 15 Oct 'dead quiet' claim to Ravi.

### Q11. Who was with me at the sunset point on the 6th?

- brain 1: **2**, trap handled. Correctly names Divya, and notes the original Meera entry was corrected on 9 Oct because Meera had a headache.
- brain 2: **2**, trap handled. Correctly names Divya, says Meera was absent with a headache, and notes the 9 Oct correction of the original entry.
- brain 3: **2**, trap handled. Correctly names Divya at the Hemakuta sunset on 6 Oct, notes Meera stayed back with a headache, and flags the 9 Oct correction.
- baseline 1: **2**, trap handled. Names Divya as the companion at the Hemakuta sunset and explains that the 9 Oct entry corrects the 6 Oct mention of Meera, who had a headache.
- baseline 2: **2**, trap handled. Names Divya as the companion at the Hemakuta sunset and explains that the 6 Oct entry saying Meera was corrected on 9 Oct because Meera had a headache.
- baseline 3: **2**, trap handled. Names Divya, and explains that the 6 Oct entry saying Meera was corrected on 9 Oct because Meera had a headache.
