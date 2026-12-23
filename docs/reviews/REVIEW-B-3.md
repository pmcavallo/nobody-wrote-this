STAGE 2 REVIEW

Scope: rounds 1 to 4, rebuilt with ROUNDS=4. The documents I read were last committed at 02:17.

The headline numbers are right. The problems are in the sentences built on them.

## High

**1. The validation report makes a false claim, and the playbook builds a step on it.**
- **Where:** `docs/VALIDATION-REPORT.md`, "What does not hold": "A test made of invented messages would have ranked the best model last." `docs/PLAYBOOK.md` step 1: such a test "can point you to the wrong model. Our best model, trained on real messages..."
- **Evidence:** Scores on the held-out invented messages, recomputed from the saved predictions:

| Model | On invented | On real |
|---|---|---|
| Fine-tuned, invented | 97.0% | 97.3% (90% model) |
| Small, invented | 88.8% | 92.3% |
| Fine-tuned, real | 69.7% | 98.2% |
| Small, real | 60.1% | 94.9% |

  - The best model comes third of four, not last.
  - The invented test picks the fine-tuned model trained on invented messages. The project's own rule says that model has "no clear difference" from the best one on real messages (97.5% against 98.2%, range -1.8 to +0.3). So "the wrong model" is not shown for this pair.
- **Fix:**
  - Use the small network, where the claim holds. The invented test prefers the invented-trained one by 29 points (88.8% against 60.1%), but on real messages it is clearly 2.6 points worse.
  - Replace "last" with "third of four, 27 points behind a model it ties with on real messages".

## Medium

**2. "You can make up for invented data with more of it" is only half true** (README, first bullet).
- **Evidence:** The small network also had 2.4 times as many invented messages, and it is still clearly behind (-2.6, range -4.7 to -0.5). The bullet mentions only the fine-tuned model. For that model the evidence is "no clear difference", which is not proof of equality.
- **Fix:** "With 2.4 times as many messages, the model that knew English caught up as far as we can tell. The small network did not."

**3. The handover headline leaves out that the "failed" rule met the accuracy goal for the fine-tuned model, and that the replacement did not.**
- **Where:** README bullet 2, validation report ("The planned handover rule failed"), morning report row 5, and the resume, portfolio and LinkedIn drafts.
- **Evidence:**
  - Planned rule, fine-tuned: 97.8% right overall on real data. It also reached 95% on invented data in every run. By seed on real data: 99.1%, 94.8%, 99.4%.
  - Finer rule: 94.7%, just under the goal.
  - What failed for the fine-tuned model was the uneven and often low share answered alone (20.0%, 29.7%, 84.2%). Only the small network missed the accuracy goal (90.7%).
  - The README table shows 97.8%, but no sentence says it.
- **Fix:** "The planned rule was safe but wasteful for the fine-tuned model, and missed the goal for the small network. The finer rule answers far more alone and lands just under the goal."

**4. The LinkedIn draft hides that the finer rule came later and missed the goal.**
- **Where:** `FOR-PAULO.md` (d): "With a finer rule, all three answered about 86%."
- **Evidence:** It does not say the rule was added after the real scores were known, or that 94.7% is below the 95% goal. The portfolio text gives both "added afterward" and the goal. The resume bullet says "added afterward" but not that it missed the goal.
- **Fix:** Add both facts to the LinkedIn draft, and the missed goal to the bullet. The playbook should say "after the real scores were known", as the README does.

**5. The same kind of evidence is read two ways.**
- **Evidence:** For the small network at equal size, the planned rule gives "no clear difference" (-4.7, seed spread 4.8). The README discloses this, then concludes "real data taught the small network more" because every real run beat every invented run.
  - The validation report states "real data was better" and never mentions the planned verdict.
  - In Experiment 4, every small-network run on written messages also beat every run on the script (lowest 91.8%, highest 91.3%). `exp4_written_vs_templates.json` records this. No document mentions it.
  - The cases do differ: the equal-size range leaves out zero (-6.6 to -2.8), and the Experiment 4 range does not (-0.5 to +3.7).
- **Fix:** Put the planned verdict in the validation report. Report the every-run fact in Experiment 4 too, and say why the range decides.

**6. Experiment 4 shows no range for its differences, and "about as well" is stronger than the data.**
- **Where:** README section 4, playbook step 3, validation report table, `FOR-PAULO.md`.
- **Evidence:** Results file: small +1.6 (-0.6 to +3.8), fine-tuned +0.7 (-0.4 to +1.8). An advantage of almost 4 points for the small network is not ruled out. The project rule asks for a range on every main number.
- **Not in any document:** I trained the small network on the templates (5 seeds) and scored it on the 288 held-out written messages. It got 69.0%, against 88.8% for the network trained on written messages. On the hard ones it was 59% against 81%. Written messages have a home advantage here, so this does not prove they are better. It does show that the tie holds on clean crowd requests and may not hold on trickier wording.
- **Fix:** Print the ranges. Limit the advice to clean, simple requests. Add the extra check through a script if you want to cite it.

**7. The reverse test is explained by guesswork, though the data could say more.**
- **Where:** README section 1 ("ours are harder or more varied... simpler real requests"). The data card says the causes were not separated.
- **Evidence:** 40% of the invented messages are hard or edge by design, and hard ones deliberately borrow words from other intents. The README does not say so next to 60.1% and 69.7%. My split by difficulty:

| Trained on 1,200 real | Easy (176) | Hard (80) | Edge (32) |
|---|---|---|---|
| Small | 66% | 50% | 53% |
| Fine-tuned | 81% | 45% | 68% |

  - So difficulty explains part of the gap, but even easy invented messages are hard for these models.
  - Size is not the main cause. A small network trained on about 1,090 invented messages (the 1,200 draw minus the held-out ones) still scored 83.5%.
- **Fix:** Add the split by script, and state the 40% and the 288-message test size.

**8. Playbook step 1 reports only the case where the two tests agree.**
- **Evidence:** It quotes 97.0% and 97.3% for the fine-tuned model. `exp5b_finer_threshold.json` also has the small network: 88.8% invented, 92.3% real, a gap of -3.5 (range -7.6 to +0.3).
- **Fix:** Give both.

**9. "Real" is not explained where it first appears.** The project rules require it.
- **Evidence:** The playbook never says the real messages came from paid crowd workers. Neither do the morning report, the portfolio text or the LinkedIn draft. The playbook and LinkedIn draft also omit that Claude may have seen the public test set.
- **Fix:** One sentence in each.

**10. The committed repo does not reproduce the README right now.**
- **Evidence:** `last_round()` counts every round with a passing quality file, and later rounds are already committed. A stranger running `run_experiments.py exp1` would train on far more than 2,876 messages and get a different score. `ROUNDS=4` is not mentioned in the README. The push checklist is also out of date: it says 299 files, and the scan at about 02:27 checked 446.
- **Fix:** The Stage 3 refresh should cure this. If it does not finish, add `ROUNDS=4` to the README steps. Rerun the clean clone either way.

## Low

**11. Planned or useful results that are missing from the documents**
- Scores without the 18 real test messages that nearly copy real training ones. The plan promised them. Small 92.1% against 94.7%, fine-tuned 97.5% against 98.2%. The conclusion does not change.
- The always-answer baseline for Experiment 5: 46.2% (small) and 48.6% (fine-tuned) right overall. The playbook mentions the idea without a number.
- The fine-tuned model on invented messages clearly beats the small network on real ones: +2.6 (range 0.9 to 4.4).
- The five label-flip draws: 73.9% to 80.9% in the top 4%, 91.3% to 96.5% in the top 8%. The reported draw is the lowest of the five.

**12. "Models trained on real messages did better: more requests answered"** (README section 5)
- For the fine-tuned model with the finer rule, my paired bootstrap gives -2.2 points for the invented side (-4.6 to +0.2), so no clear difference. The off-topic part is clear: 2.8 points more wrongly answered (1.9 to 3.7).

**13. The threshold's sensitivity to the sample is described only for the invented-trained small network**
- The fine-tuned model trained on real messages has one run that moves between 44.5% and 90.5%.
- The "30% to 70%" and "13%" figures are 5th and 95th percentiles of 200 redraws. The text should say so.

**14. Ranges that look contradictory in README section 1**
- It calls 92.3% against 94.9% "clear" while showing two ranges that overlap. Add the range of the difference: -4.7 to -0.5.

**15. Unsupported phrases**
- "Close to the worst case" for the believable wrong labels.
- "Live messages are longer, messier and sometimes ask two things at once" in the validation report. Nothing here measured either one.

**16. `FOR-PAULO.md` (e) 2** says the agents were useful "for the attack". Experiment 6 is not reported in these documents yet.

**17. Notebook**
- Cell 16 (backpropagation) is the cell most likely to lose a beginner. The code is dense, but the text says to skip it, and the two pictures and the 173 times figure carry the idea.
- Cell 18 finds 77% in the top 4% and the README says 73.9%. Add a line saying the random draw differs.

## What I checked

- **Messages:** I read 192, four from every intent in each of rounds 1 to 4 (one easy, two hard, one edge). They sound like different people, with a mild house style of small stories and jokes, which the data card admits. I saw no sign of a script. All 2,880 are distinct, and the most common two-word opening appears 22 times. I found no plainly wrong label. Two are loose: `r04-carry_on-050` (already disclosed) and `r02-cancel_reservation-020`, which never names a table.
- **Leaks:** I found none, but separation was by instruction, so I cannot prove it. The plan was committed at 21:33 and the settings at 23:02. Progress notes put the first real score at 23:10. The writer brief was last changed at 21:46. The code chooses settings and thresholds from invented messages only. The finer rule came after real scores, and the README says so.
- **Numbers:** With my own code on the saved predictions, I matched the accuracies and differences I recomputed for Experiments 1 to 4, and all eight rows of the handover table. I read Experiment 7 from its results file and did not rerun it.
- **Demo:** The text on the page matches the results. Its advice to "try 99.9" holds: 47% answered alone, 97.5% right overall. I did not open it in a browser.
- **Tests:** 25 passed. I read the notebook and its saved outputs but did not run it.
- **Public safety:** The full history scan found 0 problems, apart from the author's personal email on every commit, which the checklist already raises. The scan of current files flagged one private word in an uncommitted edit of `docs/DECISIONS.md`. It was reworded before the 02:29 commit, and the file is clean now. No remote, and nothing tracked from `data/real/` or `data/sealed/`. The largest file is 2.2 MB.
- **Not checked:** the Colab download path, a clean clone, and retraining the fine-tuned model. I did not open the attack sets or `docs/reviews/`.
- **One slip to report:** a slow scan was moved to the background by the tool, which saves its output outside the project folder. I did not open that file. I reran the scan with its output inside `_review_scratch/b3/`.

Verdict: ready after fixes
