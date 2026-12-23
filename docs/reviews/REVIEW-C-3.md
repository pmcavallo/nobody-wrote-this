# Review C-3: Stage 3, the finished project

I did not open the text of `docs/reviews/`, except lines that a public-safety word search printed. I edited no project file. My scripts are in `_review_scratch/c3/`, and `git status` was still clean at the end.

## Findings, most serious first

### 1. HIGH (a wording fix, the main conclusion survives). "It passed on invented messages" is true by construction, and no document says so.

**Where**
- The handover figure title: "the finer handover rule passed its 95% goal on invented messages".
- README section 5, including the table column "Right on invented messages".
- PLAYBOOK step 5 ("it always passed there") and VALIDATION-REPORT ("It always passed on invented messages").
- FOR-PAULO: (a) question 3, (b), and (d) in two places.

**Evidence**
- `exp5_finer()` picks the lowest threshold that gives at least 95% on 720 + 720 invented messages. It then reports the score on those same messages. The 95.1% / 95.1% can only come out at 95% or just above.
- A reader takes this as "a test on invented data passed, then real data failed". No such test on unseen invented messages was run.
- I ran one from the saved predictions, choosing on half of the invented messages and scoring on the other half, 100 splits per run:

| Model | Mean on unseen half | 5% to 95% of splits | Splits below the 95% goal |
|---|---|---|---|
| Small network | 94.7% | 91.3% to 97.9% | 54% |
| Fine-tuned model | 95.0% | 92.2% to 97.5% | 45% |

- So on fresh invented messages the rule misses its goal about half the time.
- The published ranges also hold the threshold fixed. I redrew the invented messages, chose the threshold again each time, and scored invented messages that were not used to choose it:

| Model | Right on real messages | Published range | Real minus unseen invented | Published |
|---|---|---|---|---|
| Small network | 89.0% to 95.4% | 90.0% to 93.4% | -2.9 points (-5.4 to -0.2) | -3.3 (-5.7 to -0.8) |
| Fine-tuned model | 92.4% to 96.2% | 93.3% to 95.5% | -0.5 points (-2.6 to +1.5) | -0.6 (-2.5 to +1.1) |

- "Worse on real than on invented" survives for the small network, but only just.
- "Under the goal" is true for these thresholds. It is not settled for the rule.

**Fix**
- Say "set to pass on invented messages", not "passed".
- Add the check on unseen invented messages to `results/`, and say the rule has no safety margin: it aims exactly at the line.
- Say the ranges keep the threshold fixed, or replace them.
- Change the figure title to something like "Set to give 95% on invented messages, the finer rule gave 91.8% and 94.5% on real ones".
- Playbook step 5 could then add real advice: check the setting on messages that did not choose it, and aim above the goal.

### 2. MEDIUM. "An invented test was roughly right about accuracy" holds only for models trained by the same writers.

**Where:** README section 1 (bold), PLAYBOOK step 1, VALIDATION-REPORT "What holds", and notebook section 5 ("the two land fairly close").

**Evidence: the project's own results contradict the general claim.**

| Model and training data | Invented test | Real test |
|---|---|---|
| Small, invented (90%) | 92.6% | 94.7% |
| Small, script | 64.2% (rounds 5 to 12) | 90.7% |
| Small, 1,200 real | 55.5% (rounds 5 to 12) | 94.9% |
| Fine-tuned, 1,200 real | 69.3% (held-out invented, `exp5_handover.json`) | 98.2% |

- An invented test would rank real training data last and call the script a disaster. On real messages, real data ties for best and the script shows no clear difference.
- The fine-tuned 69.3% appears in no document. It matters because it shows the problem is not special to the word-counting network.
- README gives the 55.5% in the next paragraph but does not draw this conclusion. The playbook puts the numbers in a different step.

**Fix**
- Limit the claim: "about right for models trained on the same writers' messages, and badly wrong for comparing sources of training data (55.5% against 94.9%)".
- Put this in playbook step 1 and move it out of the unqualified "What holds" list. It is a stronger reason to get real messages than the one given now.

### 3. MEDIUM. The earlier version is used for the finer rule but left out for the planned rule, where it contradicts the text.

**Where:** README first screen ("Our planned rule was too coarse and failed"), README section 5, PLAYBOOK step 5 ("gave only about 80%"), VALIDATION-REPORT, FOR-PAULO (b) and (d).

**Evidence, from `results/stage2/exp5_handover.json`**
- Fine-tuned model on invented data: the planned rule reached its goal on every run, with 98.9% on invented and 97.8% (96.9% to 98.5%) on real messages. It answered only 20%, 84% and 30% of real requests alone in the three runs.
- Small network: 90.7% on real messages, not about 80%.
- Fine-tuned model on 1,200 real messages: it answered 82.1% of real requests alone in the earlier version and 12.1% now. The model is the same in both versions. Only the invented messages used to choose the setting changed.

**Fix:** add one sentence: "In the earlier version the planned rule passed for the fine-tuned model (97.8%), but the share it answered alone ran from 20% to 84% between runs." "Unstable" is more accurate than "failed", and it supports the case against coarse steps better.

### 4. MEDIUM. "We cannot say which one did it" can be answered in under a minute.

**Where:** README section 5. VALIDATION-REPORT also leaves the cause open.

**Evidence:** I retrained the five small networks of the earlier version (2,588 messages) and crossed the pieces.

| Small network | Setting chosen on | Right on real messages | Answered alone |
|---|---|---|---|
| Earlier | Earlier invented messages | 97.3% (matches the file) | 46.7% |
| Earlier | Current ones, travel part from rounds 5 to 12 only so none was trained on | 95.2% (runs 94.1% to 96.6%) | 58.8% |
| Current | Current ones | 91.8% | 65.5% |

- Both changes matter: about 2 points from the messages that chose the setting, and about 3 from the new training set.
- Limits: 5 runs, no range computed, and the middle row uses 480 travel messages, not 720.

**Fix:** add this as a small unplanned check, or say the cause was not tested. "Cannot say" is too strong.

### 5. LOW. The fine-tuned repair result leaves out its less favorable half.

- **Where:** README section 6, "showed the same pattern, with two runs per side".
- **Evidence:** on the first attack set, `exp6_attack_and_repair.json` gives +5.4 points and the project's own verdict is "no clear difference", because the gap between runs is as large. With two runs, the "larger than the luck between runs" test is also weak.
- **Fix:** add half a sentence on both points.

### 6. LOW. README points to the predictions but never says how they did.

- **Evidence:** the plan predicted about 80% to 84% for the small network on invented data, with a clear gap to real data. The result was 92.3% to 95.1%, with no clear gap at full size. It also predicted a 10-point win over the script. Only the playbook mentions one miss.
- **Fix:** add one line in "How it worked" or Results. Being wrong in the open is a strength here.

### 7. LOW. "Our models still answered 5% to 6%" (PLAYBOOK step 6) is too broad.

- **Evidence:** this is true only for models trained on invented data at full size. The earlier small network answered 1.3%, and the models trained on real messages answered 0.8% and 1.0%.
- **Fix:** say "our models trained on invented messages, at full size".

### 8. LOW. A few labels are loose.

- `r12-book_hotel-038`: "the terminal floor in Madrid is my hotel tonight apparently". It never asks for a room.
- `rep-cancel_reservation-033`: not going to a 7 pm reservation because the suitcase is lost. Lost luggage is a fair reading.
- `r04-carry_on-050`: already admitted in the data card.

### 9. LOW, for Paulo. Personal email in the history.

All 38 commits carry his personal email address, which becomes public on push. This needs his decision in PUSH-CHECKLIST.md, which I was told to skip.

## What I checked

1. **Messages.** I read 120 plain messages (10 per intent: 4 easy, 4 hard, 2 edge) and 24 repair and sealed attack messages. Apart from finding 8, the labels are right. They sound varied, with a mild house style of small stories and jokes, which the data card admits. No two-word opening appears more than 44 times in 8,640. I saw no sign of script-made text. `rewrite.py` only puts supplied text in place.
2. **Leaks.** The plan was committed at 21:33 and the settings at 23:02. The first real score was at 23:10 by the progress log. Tuning and thresholds use invented messages only in the code. The attack, diagnosis and repair briefs hold no real scores or messages, and the sealed predictions sit in their own folder. I cannot prove that no agent opened a forbidden file, and the README says the same.
3. **Numbers, with my own code from the saved predictions.** All match.
   - Main result: 95.1% and 97.7%. Against real training data: +0.2 (-1.7 to +2.2) and -0.5 (-1.6 to +0.6).
   - Equal size: -4.7 and -2.9.
   - Experiment 6: 62.0% against 55.2% on the sealed attack (+1.3 to +12.5 with my draws).
   - Handover: 91.8% and 94.5%.
   - `check_numbers.py` flags one number, in the morning report I was told to skip. It only checks that a number exists somewhere in `results/`, so it cannot catch findings 1 to 3.
4. **Claims.** I read README, PLAYBOOK, VALIDATION-REPORT, FOR-PAULO, AGENTS, DATA-CARD, DECISIONS, the notebook, the demo text and all five figures. Apart from the findings above, the wording matches the ranges. The other four figure titles are fair, and so are the resume bullets.
5. **Teaching.** The notebook ran top to bottom in 44 seconds using the local files. The backpropagation cell is clear and its example is well chosen. The hardest code is in section 8, and the text tells readers they can skip it. The download route cannot be tested before the push.
6. **Public safety.** The scan found 0 problems in 565 tracked files. My search for university, course, employer, machine and path terms found only harmless uses. All 25 tests pass. There is no remote, no real message text is tracked, and the largest file is about 2 MB.

**Not checked:** the demo in a browser, the fine-tuned model from scratch, the clean clone, and the contents of earlier reviews.

Ready after fixes.
