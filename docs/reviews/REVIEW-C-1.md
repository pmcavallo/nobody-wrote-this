REVIEW C: findings, most serious first

**1. HIGH. The headline handover failure ("aimed at 95%, gave about 80% on real traffic") is presented as a gap between invented and real data. Most of it is not.**
- Where: README first screen (second bullet) and section 5 opening; PLAYBOOK step 5; VALIDATION-REPORT "What does not hold"; `docs/figures/handover.png` title; FOR-PAULO (b), (d), and the third resume bullet ("Found where synthetic data fails: a handover rule set to be right 95% of the time gave about 80% on real traffic").
- Evidence, `results/exp5_handover.json`:

| Trained on invented | Planned rule, on invented messages | Planned rule, on real messages |
|---|---|---|
| Small network | 84.3% | 79.9% |
| Fine-tuned model | 82.5% | 79.7% |

- The planned rule never reached 95% on invented messages, on any seed. It hit the end of the 0.01 grid at 0.99. So roughly 11 to 12 of the 15 missing points were already visible without any real data.
- The real invented-to-real gap is in the finer rule: 95.1% to 91.8% (small) and 95.1% to 94.5% (fine-tuned).
- `docs/AGENTS.md` says a reviewer already showed "our own rounding" caused the earlier striking result. The headline now rests on the same rounding. Section 5 discloses part of this in one later bullet. The first screen, playbook, resume bullet and LinkedIn draft do not.
- "It did not teach it when to stay silent" (LinkedIn) is too strong for a model that got 94.5% against a goal of 95%, "too close to call".
- Fix:
  - Lead with the finer-rule numbers, labeled as added later.
  - Say the planned rule failed on invented messages too, because its steps were too coarse.
  - Add an "on invented messages" column to the section 5 table.
  - Rewrite the resume bullet, LinkedIn, portfolio and figure title to match.

**2. HIGH. "About seven times as much [invented data] for the small network" is contradicted by the project's own runs.**
- Where: README first screen, first bullet.
- I recomputed this from the saved predictions, small network against 1,200 real messages (94.9%):

| Invented messages | Score | Difference (95% range) | Verdict |
|---|---|---|---|
| 2,876 | 92.3% | -2.6 (-4.7 to -0.5) | clear |
| 4,316 (`base_plain`, rounds 1 to 6) | 94.0% | -0.9 (-2.8 to +1.1) | no clear difference |
| 8,635 | 95.1% | +0.2 (-1.7 to +2.1) | no clear difference |

- By the project's own rule the gap stopped being clear at about 3.6 times, not 7. The "2.4 times" for the fine-tuned model uses the first size with no clear difference, while "seven times" uses the largest size tried. The two figures use different definitions.
- "No clear difference" is also not "match". The ranges still allow a gap of 2 to 3 points.
- Fix: something like "The gap was no longer clear at 3.6 times as much data for the small network and 2.4 times for the other model." Save the 4,316-against-real comparison to a results file first. It is not in one now.

**3. MEDIUM. The wrong cause is given for the handover result.**
- Where: README section 5 ("Not well enough if the setting comes from invented messages alone") and PLAYBOOK step 5 ("Do not trust a setting that was chosen on invented messages").
- Evidence: the models trained on real messages had their thresholds chosen on the same invented messages. All four rows met 95% on real traffic: 95.6%, 98.6%, 100%, 98.7%.
- So an invented-only setting did not fail by itself. What missed was training and choosing the setting both on invented data. For real-trained models the invented messages are a harder test (55.5% accuracy), so the setting came out overly careful.
- Fix: say exactly that. The advice "check it on real messages" still stands.

**4. MEDIUM. The sealed files are still ignored by git, although all writing is finished.**
- Where: `.gitignore` line 12, `data/sealed/`. Its own comment says the line is removed after the last message.
- `docs/DATA-CARD.md` sends readers to `data/sealed/attack_b`, which a clone will not contain. A stranger cannot rerun or check the 62.0% against 55.2% result, the sealed half of the "trickier wording" table, or Experiment 8.
- Fix: commit `attack_b`, the flip key, the first attack set's errors and the large model's labels, after confirming they hold no real text. Otherwise say plainly in the README and data card that they are withheld.

**5. MEDIUM. The clearest teaching cell uses a message whose label is arguable.**
- Where: notebook section 7 (cell 16). The "WRONG and sure" example is "Still no pasta table booked", labeled `restaurant_reservation`. The network says `confirm_reservation`.
- A student can reasonably side with the network. The lesson then becomes "the network was punished for a fair answer". The note under the picture admits this can happen, but it blunts the main point.
- Fix: choose the most confident mistake whose label nobody would dispute, and move the "maybe the label is wrong" idea to section 8.

**6. MEDIUM. Two statements about handover and training data do not hold across the project's own results.**
- "Models trained on real messages ... the finer rule let them answer fewer requests alone." At full size, the fine-tuned average of 74.3% hides runs of 85%, 86% and 52%. One run creates most of the gap to 88.1%. In `results/stage2/exp5b_finer_threshold.json` the direction is reversed: small 58.3% real-trained against 46.7% invented-trained, fine-tuned 88.1% against 85.9%.
- "More data made the models too sure of themselves" and "with more data the same rule gave a different result." The set used to choose the threshold also changed between the two stages, from 288 to 720 messages of each kind. For the fine-tuned model the finer rule barely moved (94.7% to 94.5%).
- Fix: show the spread between runs in the table, drop the general claim, and name the changed calibration set as a second possible cause.

**7. LOW. "About as well" for 720 fine-tuned against 8,635 small.**
- Where: README section 3, PLAYBOOK step 2, `size_curve.png` title.
- The verdict follows the rule: -1.0 (-3.0 to +0.9). But every small-network run beat every fine-tuned run, and the results file records that. The README discloses this pattern for the 1,200 comparison and the script comparison, but not here. Add the same sentence.

**8. LOW. "New attacks" are close relatives of the first set.**
- Both attack sets came from the same brief, the same model and the same target network. I found pairs with the same idea, for example `atkA-cancel_reservation-017` and `atkB-cancel_reservation-018` ("she said no...", table for two on Saturday), and `atkA-car_rental-014` and `atkB-car_rental-002` (moving a couch, pickup).
- Fix: one sentence in section 6 saying the result covers attacks of the same kind, not any attack.

**9. LOW. For Paulo to accept.**
- Every commit carries his name and a personal [provider removed] address, which becomes public on push. `scan_public.py --history` is built to print this. Make sure it is in PUSH-CHECKLIST.md.
- `check_numbers.py` reports that 8,640 is in no results file. It is the sum of the round counts in `leak_check.json`. Save the total.

---

**What I checked and found clean**

- **Messages.** I read about 420: 168 from rounds 5 and 7 to 12, 72 repair, 36 from attack A, 96 from attack B and 48 off-topic.
  - Voices and lengths vary, and I saw no sign of script-made text. Across the 12 plain rounds, no three-word opening appears more than 5 times in an intent.
  - I found no plainly wrong label. Loose ones: `r05-restaurant_reviews-032` (no request), the "pasta table" message above, and `atkA-restaurant_reviews-002`, which the diagnosis agent already flagged.
  - A house style of small stories and jokes is visible. The data card says so.
- **Leaks.**
  - The plan was committed at 21:33 and revised at 21:40. Settings were frozen at 23:02. The progress log puts the first real score at 23:10.
  - In the code, tuning and threshold choice use invented messages only.
  - No restaurant name invented for the sealed attack appears in the repair set. One, "Casa Inventada", appears once in round 6. "Blue Ladle" is in attack A and twice in repair, but it was already in rounds 1 and 3, so I do not read it as a leak.
  - The closest repair-to-sealed pair had a word overlap of 0.5. Separation was by instruction only, as the README says, so I cannot prove no agent opened a file.
- **Numbers.** With my own code, from the saved predictions, I recomputed accuracy for every training set, the main differences and their ranges, the sealed-attack comparison (+6.8, 1.2 to 12.5), and all eight handover rows. All match the results files and the README within rounding. I did not retrain anything.
- **Notebook.** I read every cell and its saved output but did not rerun it. Apart from finding 5, a beginner can follow it. The densest cells are marked as skippable.
- **Demo.** I read the page source and the saved check (50 messages, largest difference 0.0000002). I did not open it in a browser.
- **Tests.** 25 passed.
- **Public safety.** The scan of 466 tracked files found 0 problems. No file from `data/real/` is tracked. The largest file is 2.2 MB.

**Could not check**
- **History scan:** no result. One run went to the background and its output was saved outside the project folder, so I did not open it. A second run was cut off by my 110-second limit. Run it again before any push.
- **Not opened:** `docs/reviews/`, MORNING-REPORT.md, PUSH-CHECKLIST.md and `handoffs/`, as instructed. One line of MORNING-REPORT.md showed up in the number checker's output.

My scripts are in `_review_scratch/c1/`. I changed no project file.

**Verdict: ready after fixes.**
