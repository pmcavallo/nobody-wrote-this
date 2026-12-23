# Review C, Stage 3: findings, most serious first

The figures I checked in the README tables, playbook and validation report match `results/`. The problems are in what some conclusions rest on and what is left out.

## High

**H1. The headline handover finding reversed for the small network between two versions of the project, and most documents do not say so.**
- **Where:** README bullet 2 and section 5; PLAYBOOK step 5; VALIDATION-REPORT "What does not hold"; FOR-PAULO (b), resume bullet 3 and LinkedIn.
- **Evidence:** same finer rule, share right with off-topic counted, invented then real:

| Model | Version | Invented | Real |
|---|---|---|---|
| Small | 2,876 messages (`results/stage2/exp5b_finer_threshold.json`) | 95.3% | **97.3%** (95.9 to 98.5), clearly passes |
| Small | full data | 95.1% | 91.8% (90.0 to 93.4), fails |
| Fine-tuned | 2,876 messages | 95.2% | 94.7% (93.6 to 95.8) |
| Fine-tuned | full data | 95.1% | 94.5% (93.3 to 95.5) |

- "Looked better on invented messages than on real ones" is supported in one of the four cases. I bootstrapped the real-minus-invented gap on the full data:
  - Small: -3.3 points (-5.9 to -1.0).
  - Fine-tuned: -0.6 (-2.3 to +1.3), so no clear difference.
- The README mentions 97.3% only in its last bullet, as "the setting did not stay put". It never says that version met the goal on real messages.
- The validation report gives only the change from 46.7% to 65.5% answered alone, and leaves out the pass. The playbook and FOR-PAULO do not mention the earlier version's result.
- **Fix:** say it plainly: "For the small network a setting chosen on invented messages passed on real ones in one version (97.3%) and failed in the next (91.8%). For the fine-tuned model there was no clear difference." The supported lesson is "you cannot tell without real messages, and check again after retraining", not "invented data flatters the setting". Change README bullet 2, playbook step 5, the validation report and resume bullet 3.

**H2. Playbook step 1 uses the wrong evidence, and the project's own results point the other way.**
- **Where:** PLAYBOOK step 1: "A test made of invented messages gives the wrong picture", supported by the network trained on **real** data scoring 55.5% on invented messages.
- **Evidence:** a reader of this playbook trains on synthetic data and tests on synthetic data. For that case, `invented_test_against_real_test` in `results/exp5b_finer_threshold.json` shows:

| Model | Held-out invented | Real | Difference |
|---|---|---|---|
| Small | 92.6% | 94.7% | -2.1 (-4.5 to +0.3) |
| Fine-tuned | 98.6% | 97.7% | +0.8 (-0.4 to +2.1) |

- No clear difference in either case, so for accuracy the invented test was roughly right. I recomputed the four scores from the saved predictions.
- None of the README, playbook, validation report, data card or FOR-PAULO reports this. Notebook section 5 says "Here the two land fairly close", so the notebook and playbook contradict each other.
- **Fix:** report this result in the README and rewrite step 1. For example: "Our invented test landed within about 2 points of the real one. We only know that because we had real messages. The handover setting did not carry over as reliably."

## Medium

**M1. "On trickier wording the script fell far behind, 64% against 88%" is mislabeled, and its bias is missing where people will read it.**
- **Where:** README bullet 3; PLAYBOOK step 3; the validation table; FOR-PAULO (a) question 1 and (b).
- **Evidence** (`exp4b_harder_wording.json`):
  - 60% of that test is messages we labeled `easy`. The script loses there too, 73.2% against 92.7%. So the gap is not specific to tricky wording.
  - The network trained on 1,200 **real** messages scores 55.5% on the same test, below the script's 64.2%. On the sealed attacks they tie, 30.2% and 30.0%. The test largely measures closeness to our writers' style.
- README section 4 admits the home advantage. The headline, playbook step 3 and validation table do not. "If your users write in unusual ways, pay for variety" goes beyond this evidence.
- **Fix:** call it "on more messages from our own AI writers". Put the home-advantage caveat and the 55.5% next to the number, and soften the playbook advice.

**M2. "Invented messages can set the rule when the model learned from real ones" rests on very few answers.**
- **Where:** README section 5, third bullet and the four "Real" rows. The validation report says such models "met the goal".
- **Evidence:** number of the 720 invented travel messages those models answered at the chosen setting:

| Model trained on real | Rule | Answered, by run |
|---|---|---|
| Small | finer | 26 to 41 |
| Fine-tuned | finer | 48, 129, 147 |
| Fine-tuned | planned | 6 to 8 (this is the "100%") |

- The small planned rule never reached the goal on invented messages (83.7%). Its real score of 95.6% has a range of 94.3 to 96.8, which includes 95. The README calls 94.5% (93.3 to 95.5) "too close to call" but counts 95.6% as "above the goal".
- **Fix:** write "came out above the goal here, but the setting was picked from as few as 6 answers, and one model's runs differ from 52% to 86% answered alone". Apply the "too close to call" wording both ways.

**M3. A result that puts the repair finding in perspective is not reported.**
- **Where:** README section 6 and PLAYBOOK step 8.
- **Evidence:** in `extra_all_plus_repair.json`, the small network on all 8,635 plain messages gets **68.1%** on the sealed attacks. That is more than the 62.0% for base plus repair. All plain plus repair gets 73.1%, which is +5.0 (2.3 to 8.0) and clear. On real messages it is 95.4% against 95.1%, no clear difference. A search for 68.1 and 73.1 in the README, docs and FOR-PAULO finds nothing.
- "The network still gets more than a third of the attacks wrong" is true only of the 4,316-message version, not of the 8,635-message network in the headline.
- **Fix:** add one sentence with 68.1% and 73.1%. It helps both sides: more plain data also defends, and repair still adds to it.

**M4. The notebook's handover section can teach the wrong lesson.**
- **Where:** notebook section 6, and the exercise and question 3 in FOR-PAULO (a).
- **Evidence:** at 0.70 it prints "right 96% of the time", which leaves out off-topic messages, next to "wrongly answers 65%". The README and question 3 use a 95% goal that counts off-topic answers as wrong. By that measure 0.70 gives about 58%. A student could conclude that 0.70 meets the goal.
- **Fix:** print a fourth line, "Counting off-topic answers as wrong, x% of its answers are right", and add it to the exercise.

## Low

- **L1. README bullet 1** says invented data scored "4.7 and 2.9 points lower" at equal size. It leaves out that the planned rule calls the 4.7 "no clear difference". Section 1 explains this well. Add "(by our strict rule, only the second is clear)".
- **L2. Resume bullet 3** says the rule was "refined during the project". It was refined after real scores were known. An interviewer could press on this, so say it.
- **L3. PLAYBOOK step 4** says "Tripling". 2,876 to 7,771 is 2.7 times. Write "almost tripling".
- **L4. PLAYBOOK step 8** does not say that 62.0% and 55.2% are for the small network.
- **L5. LinkedIn draft** says the first rule "failed everywhere". Models trained on real messages passed on real ones. Write "failed on both kinds of messages".
- **L6. Portfolio text** is 289 words by a raw count that includes the title. The target was about 250.
- **L7. Notebook cell 8** (words into numbers) and **cell 18** (five networks) are the likeliest to lose a beginner. Cell 18 says it can be skipped. Cell 8 does not, and should.
- **L8. Author email.** All 37 commits carry a personal email address. It is already item 1 in PUSH-CHECKLIST, so Paulo only needs to decide before the push.

## What I checked

**Messages: good.**
- I read 168: 120 plain (10 per intent, all three difficulties), 16 repair, 16 off-topic and 16 from the first attack set.
- They read as varied people, with a mild house style of small stories and jokes. I saw no sign of a script. There are no duplicates across 8,640, and the commonest two-word opening appears 44 times.
- They are longer and more spread out than the real ones: median 13 words against 10, 95th percentile 36 against 19.
- No label is plainly wrong. Four are arguable:
  - `r03-confirm_reservation-038`
  - `r06-restaurant_reviews-029` (a statement, not a request)
  - `r09-restaurant_reservation-018`
  - `atkA-restaurant_reviews-002` (already noted in WEAKNESSES.md)

**Leaks: none found.**
- The last change to `docs/PLAN.md` was at 21:46, settings were frozen at 23:02, and the first scores were committed at 23:25. The writer brief has not changed since 21:40.
- The threshold code uses only invented messages.
- The attack, diagnosis and repair briefs contain no real scores.
- The attack sets share no invented restaurant names that my pattern could find. Closest word overlap is 0.58 between the two attack sets and 0.50 between repair and the sealed set.
- Agents were separated by instruction only, which the README says.

**Numbers.**
- My own network code, 2 runs each: 94.8% and 95.8% on real training data, 95.8% and 95.3% on all invented. This agrees with the reported 94.9% and 95.1%.
- I recomputed the finer handover result from saved predictions with my own code: 95.1% to 91.8%, and 95.1% to 94.5%. Exact match.
- I also chose the setting on half of the invented set and scored the other half. Unseen invented messages gave 94.7% (small) and 95.0% (fine-tuned), so in-sample selection explains little of the small network's gap.
- `check_numbers.py` flags only one number, in MORNING-REPORT.md, which I was told to skip.

**Figures.** I viewed all five. The titles match the results. The handover title is accurate but needs the H1 context.

**Demo.** I read the page text and code. The text matches `demo_check.json`. I did not open it in a browser.

**Tests.** 25 passed.

**Public safety: clean apart from L8.** None of the five private words is in the full history. My searches of tracked files and history found no machine names, local paths, course names or keys. The README, FOR-PAULO and the demo have no em dashes, and the working tree was clean.

**Not checked.** I did not rerun the notebook or a clean clone, retrain the fine-tuned model, rescore Experiment 8 from its labels, or read the 240 sealed attack messages. I did not open `docs/reviews/`, so I cannot confirm statements about what earlier reviewers found.

**Verdict: ready after fixes.** H1 and H2 need changes to text only, with no new runs.
