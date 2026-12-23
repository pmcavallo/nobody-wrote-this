INDEPENDENT REVIEW, STAGE 2 (rounds 1 to 4, off-topic, Experiments 1, 2, 3, 4, 5, 7, morning files)

The accuracy results reproduce. The handover headline does not hold: it comes from how the threshold grid was built, and it appears in almost every document.

## High

**H1. "Three identical training runs answered 20%, 30% and 84%" is caused by rounding the threshold to 0.01, not by invented data.**
- Where:
  - README: top bullets, section 5 and the handover figure title
  - PLAYBOOK step 5
  - VALIDATION-REPORT "What does not hold"
  - MORNING-REPORT, Experiment 5 row
  - FOR-PAULO: class question 3, portfolio text, resume bullet 3, LinkedIn draft
- Evidence: I reloaded the saved predictions and applied the same rule (lowest threshold with at least 95% right on the same 288 + 288 invented messages). The only change was to try every observed confidence value instead of steps of 0.01.

| Fine-tuned, seed | Grid of 0.01: threshold, real requests answered | Every value: threshold, real requests answered | Right overall on real, off-topic counted (every value) |
|---|---|---|---|
| 0 | 0.99, 20.0% | 0.98157, 86.5% | 94.3% |
| 1 | 0.98, 84.2% | 0.97831, 84.3% | 94.6% |
| 2 | 0.99, 29.7% | 0.98144, 86.8% | 95.1% |

- With a finer step the three runs agree within 3 points. They land at about the 95% they were asked for.
- The instability also appears when the threshold is chosen on **real** messages with the 0.01 grid. I used 60 random half-splits of the real data. Seed 0 had a median of 20% answered. Seed 1 found no valid threshold in 55% of splits. Seed 2 ranged from 26% to 89%. With every value allowed, all three seeds had medians of 84% to 88%.
- So "set yours on real messages" does not fix this problem, and the project never tested that advice.
- README and VALIDATION do say that confidence piles up at the top, and VALIDATION mentions the 0.01 steps. Both still blame invented data or the model.
- Fix: the 0.01 step was fixed in the plan, so keep that result and label it as the planned one. Add the finer-step result beside it as an after-the-fact check, written by a script to `results/`. Rewrite the finding along these lines: "A threshold rounded to two decimals can swing a model from 20% to 84%. With finer steps, the setting chosen on invented messages carried over to real ones." Rewrite or remove PLAYBOOK step 5, the figure title, the resume bullet, the LinkedIn paragraph and class question 3.

**H2. "The small network never reached 95%" is also a grid effect.**
- Where: README section 5, VALIDATION-REPORT "never met the 95% goal", MORNING-REPORT Experiment 5 ("missed the 95% goal as predicted").
- Evidence: all five seeds chose 0.99, the last value on the grid (`GRID = np.arange(0, 1.0, 0.01)` in `run_experiments.py`). Above 0.99, every seed reaches the goal on invented messages:
  - Thresholds from 0.99887 to 0.99937, with 95.1% to 95.6% right.
  - On real messages those settings give 96.6% to 97.9% right, answer 43% to 49% of requests, and wrongly answer 0.9% to 1.7% of off-topic messages.
- One caution: this is sensitive to the small calibration set. When I resampled it, 0% to 8% of draws found no valid threshold, and the share of real requests answered moved between roughly 26% and 70%.
- The demo slider also stops at 99, so a visitor cannot reach the setting that works.
- Fix: say "not at any setting up to 0.99", report the extended search beside it, and extend the demo slider.

## Medium

**M1. "A test made of invented messages gave the wrong picture" is not supported.**
- Where: PLAYBOOK step 1; notebook section 5 ("The two scores differ, and that is the lesson").
- Evidence:
  - Small network: 88.8% on 288 held-out invented messages, 92.3% on real. My 95% range for the difference is -0.4 to +7.6 points, which includes zero. By the project's own rule that is "no clear difference".
  - Fine-tuned model: 97.0% invented, 97.3% real (range -1.7 to +2.5). For that model the invented test gave the right picture, and no document says so.
  - The stated cause (harder messages) fits the small network's scores by difficulty: 94.4% easy, 81.2% hard, 76.9% edge. It was not tested.
- Fix: report both models and soften the wording. The advice to get a real test set still stands, because without one you cannot know.

**M2. The handover result for the real-trained models is missing.** The plan says the reference goes through the same steps, and `exp5_handover.json` has the numbers. No document mentions them.

| Fine-tuned model trained on | Answers real requests alone | Off-topic wrongly answered | Three runs |
|---|---|---|---|
| Real | 82.1% | 1.2% | 81% to 83% |
| Invented | 44.6% | 1.6% | 20% to 84% |

- For the small network, trained on real: 76.6% answered, 3.5% off-topic, 95.6% right overall. Trained on invented: 70.1%, 6.6%, 90.7%.
- Leaving out a comparison that favors real data looks selective.
- Fix: add these rows, with the H1 caveat.

**M3. The headline comparison uses 2.4 times as many invented messages.**
- Where: README first bullet and table, LinkedIn, portfolio, resume bullet 2.
- Evidence: 97.5% against 98.2% compares 2,876 invented messages with 1,200 real ones. The README table gives a count only for the real row. The fine-tuned model was never run at equal size. The nearest evidence is 716 invented messages at 94.1%.
- Fix: put both counts in the table and in every short version. State that equal size was not tested for the fine-tuned model.

**M4. The equal-size gap for the small network is understated.**
- Where: README section 1, "We do not call that one clear".
- Evidence: the gap is 4.7 points, with a range of 2.8 to 6.6. Every invented run (best 92.2%) is below every real run (worst 94.5%). When I resampled runs and messages together, the range was 2.3 to 7.3 points. The "larger than the best-to-worst seed gap" rule compares an average with the spread of single runs, so it is too strict here. The effect is to soften a result against invented data.
- Fix: keep the planned verdict, but add that every real run beat every invented run and that a range including training luck still leaves out zero.

**M5. PLAYBOOK step 2 is false.**
- "That step was worth more than any other change we tested" refers to 5.2 points. Going from 120 to 720 messages added 27.4 points (small) and 10.1 points (fine-tuned).
- Fix: "worth about as much as four times the data" (720 to 2,880 added 4.9 points for the small network).

**M6. The wrong-label result uses easy mistakes, and the documents do not say so.**
- Where: README section 6, PLAYBOOK step 7, VALIDATION, and the figure.
- Evidence: labels were flipped to a random other intent. Real mistakes usually go to a similar intent. I flipped the same 115 messages to the likeliest wrong intent instead. The top 4% then found 53.9% (not 73.9%), and the top 8% found 70.4% (not 91.3%).
- This was one flip draw with one network. I picked the likeliest intent with the same kind of network that does the ranking, so it is close to a worst case.
- Fix: say the flips were random and that realistic mistakes are harder to find. Consider adding this check to `results/`.

**M7. The required reading of the 20 highest-loss unflipped messages is not reported.**
- The rules ask for an honest verdict on whether they are labeling mistakes. The list is in `exp7_wrong_labels.json`, but the only text is "some of them are fair criticism" in the data card.
- My reading: most are correct but hard. `r02-cancel_reservation-011` never mentions a table or a booking. `r04-carry_on-050` ("Bunch of house keys. Trouble at security?") is only loosely about cabin bags.
- Fix: add one or two sentences with a count.

**M8. Morning files are incomplete.** `PUSH-CHECKLIST.md` does not exist and `handoffs/` is empty. MORNING-REPORT points to the checklist for the email question. MORNING-REPORT also has no answer to "is this good enough to teach?", which the rules require. Stage 3 should not start before these exist.

## Low

- **L1. Labels I would question** (label only implied, or a second reading is fair):
  - `r01-car_rental-014`, `r01-book_flight-025`, `r02-car_rental-002`, `r02-cancel_reservation-011`
  - `r03-travel_alert-008`, `r04-travel_alert-026` (could be a hotel request), `r04-carry_on-050`
- **L2. House style.** Small stories, a twist, a chatty aside. 159 of 2,880 messages open with a word like "and", "so", "but" or "which", as if mid-conversation. The data card already admits a house style.
- **L3. LinkedIn draft** says the demo and findings "are public". That is true only after the push.
- **L4. Plain `pytest`** from the project root currently fails with three collection errors, because it also collects `_scratch/clean-clone/tests`. `python -m pytest tests` passes (25 passed). A stranger's clone has no `_scratch`, so they should not hit this. Adding `testpaths = tests` would settle it.
- **L5. `check_numbers.py`** reports 0 problems, but it only checks that a number exists somewhere in `results/`. It cannot catch M1, M3 or M5. Do not present it as proof that the claims are right.
- **L6. Notebook.** A beginner can follow sections 1 to 6. The cell most likely to lose them is the backpropagation code in section 7 (`retain_grad`, `-scores.grad[0]`, `norm`). The text and picture around it are clear. Add one line telling readers to skip the code and look at the two charts. Section 8 also trains five more networks with little explanation.

## What I checked and found clean

- **Messages.** I read about 240 plain messages (five per intent per round), 60 more hard and edge ones, and about 40 off-topic ones. They read as individually written. I saw no sign of a script. The commonest three-word opening appears 10 times in 2,880.
- **Main result, my own code.** I retrained the small network with separate code and new seeds: 92.3% invented, 95.2% real (reported 92.3% and 94.9%). From the saved predictions I recomputed every mean in Experiments 1 to 4 and the ranges for the main comparisons. They match the results files, README and MORNING-REPORT.
- **Experiment 7.** Rerunning the project's ranking code gave 73.9% and 91.3%, as reported.
- **Order of events.** The plan was committed at 21:33 and the settings at 23:02. The first real-score file is stamped 23:11 to 23:12, and PROGRESS.md says 23:10. The code chooses settings and thresholds on invented messages only.
- **Leaks.** The briefs contain no real message and no real score. All agents share one folder, so separation is by instruction only. The documents say so. I cannot verify what each writer opened.
- **Public safety.** The scan found 0 problems in 299 tracked files and 0 in the full history. A separate search for university, employer and machine terms found nothing private. There is no remote, the tree is clean, and the largest file is 2.2 MB. The author's personal email is in every commit, and MORNING-REPORT already flags it.
- **Notebook.** Saved outputs are present with no errors, and its scores are close to the README's.

## What I did not check

- I did not retrain the fine-tuned model, as instructed. Its numbers come from the saved predictions.
- I did not open the demo in a browser, run the notebook myself, or repeat the clean-clone steps.
- I did not open `docs/reviews/`, `attack_a` or `attack_b`. One text search over tracked files returned single lines from two earlier review reports, about public safety and the author email. They did not shape the findings above.
- So I cannot confirm MORNING-REPORT's statement that no High finding was declined.

My scripts are in `_review_scratch/b1/`: `recompute.py` (H1, H2, main numbers), `more.py` (M1, real-data thresholds), `exp7.py` (M6), `own.py` (retraining).

**Verdict: ready after fixes.** H1 and H2 must be fixed before anything is published or taught.
