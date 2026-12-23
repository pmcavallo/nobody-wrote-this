I found no High findings. Every number I checked matches `results/`, and both recomputations agree. The main problems are in the wording of the README's first screen.

## Medium

**1. The README's answer does not quite answer its own question.**
- Where: README, first screen.
- Evidence: The question is about "a model that learned **only** from data nobody wrote". The "mostly yes" rests on DistilBERT, which first learned English from a lot of human writing. The model that did learn only from invented messages is the small network, and that is the one with the uncertain result (92.0% against 95.2% without one-letter words, a clear gap). A sharp reader will notice that the evidence for "yes" comes from the model that does not fit the question.
- Fix: Keep the order Paulo asked for, but say it. For example: "That model had already read a lot of human English. The small network, which had not, is less certain: its result depends on counting one-letter words."

**2. "No outside person has reviewed the project" sits badly with "an outside check".**
- Where: `docs/VALIDATION-REPORT.md` says the one-letter result was added "because an outside check pointed to it", and its last line says "No person outside the project has reviewed it yet". `docs/DECISIONS.md` 31 mentions "an outside check with separate code". The README limits say "No outside person has reviewed the project."
- Evidence: The published files never say who or what did the outside check, so they read as a contradiction. I could not tell from the files either.
- Fix: Ask Paulo, then name the kind of check once (for example "a separate AI session with its own code", if that is true). If a person did it, change the "no outside person" sentences.

**3. Finding 1 is firmer than the project's own rule allows.**
- Where: README finding 1, and "Both needed more invented messages than real ones" in the opening.
- Evidence: For the small network at 1,200 each, `exp1_invented_vs_real.json` gives -4.7 points (-6.6 to -2.8) but the verdict "no clear difference", because the invented runs spread by 4.8 points. The validation report explains this. The README states 4.7 with no caveat. The 2.9 for the other model is clear.
- Fix: Lead with the 2.9. For the small network, add something like "4.7, though that varied a lot with which messages were drawn".

**4. The one-letter caveat is missing where the small network's tie is repeated.**
- Where: the "How close is it to training on real data?" row in `docs/VALIDATION-REPORT.md` says "No clear difference". The caveat comes much later, under "What does not hold". `docs/PLAYBOOK.md` never mentions it, although step 2 uses the 95.1% and step 4 is about closing the gap.
- Fix: Add "but see one-letter words below" to the table row. Add one sentence to the playbook, such as "Check that the score does not hang on a small text-handling choice: ours fell 3.1 points without one-letter words."

**5. The handover finding leaves out what "right" counts.**
- Where: README finding 2.
- Evidence: 97.3% and 91.8% assume half of all messages are off topic and count any answer to those as wrong. On travel messages alone, the finer rule was right 100% of the time for the small network. Without this, a reader will think it misreads 8% of travel requests. The demo shows "100% of those answers were right" beside "91.6%", so someone going from the README to the demo sees an apparent conflict.
- Fix: Add "with half the messages off topic, and any answer to those counted as wrong". The README is at exactly 700 words, so something must be cut.

## Low

**6. Two names for one model.** The README table says "Model that already knew English", the chart below it says "Fine-tuned model", and step 2 says "DistilBERT". Fix: use "Model that already knew English (DistilBERT, fine-tuned)" once in the table, or relabel the chart.

**7. The steps are out of order.**
- Where: README "How it worked", step 3.
- Evidence: Git shows the predictions were committed at 21:33, with round 1. The first real score came at 23:25, after 2,880 messages. Rounds 5 to 12, the attack and the repair came after that. The README puts predictions after the models learned, and "sealed until then, decided" suggests one test at the end. The plan did fix in advance that sizes would grow and be rescored.
- Fix: Move predictions to the front, and say the same 600 were scored again as the data grew.

**8. "Against 55.2% without them" is loose.** README finding 4. The 55.2% network got the same number of extra plain messages. With no extra messages it was 45.2%. Fix: "against 55.2% with the same number of ordinary messages".

**9. The demo's "chosen on invented messages alone" is true but incomplete.**
- Where: `docs/index.html`, under Careful and Balanced.
- Evidence: The thresholds do come from invented messages. But the finer rule, and Careful's 97% goal, were both picked after real scores were known. `DECISIONS.md` 20 says this for the finer rule. Number 32 does not say it for Careful.
- Fix: Add "The rule itself was added after we had seen real scores" to the page, and the same for Careful in number 32.

**10. The `LICENSE` file does not state the limit.** It is plain MIT text covering "software and associated documentation files". The code-only limit is only in the README, the data card and `data/README.md`. Some messages also sit outside `data/`, for example in the notebook. Fix: have `data/README.md` say "these messages, wherever they appear in this project". Whether to add a line to `LICENSE` is Paulo's call.

## Your three questions

1. **Do the numbers match?** Yes, for everything I checked.
2. **Could a hiring manager explain it after the first screen?** Mostly. It is about 170 words, and synthetic data, crowd workers and the larger invented set are all there. They would likely get three things wrong: that the "yes" model learned only from invented data (1), that the chart shows a different model from the table (6), and, just below the first screen, what 91.8% means (5).
3. **Is anything overstated or contradictory?** Findings 1 to 5 and 8 on wording, and 2 as the apparent contradiction.

## What I ran

**One-letter words.** I used my own script with no project imports, and trained 10 networks (5 seeds on each training set). The current-setting scores come from the saved predictions.

| Comparison | Mine | Range |
|---|---|---|
| Invented, two or more letters | 92.03% | 90.0 to 94.0 |
| Real, two or more letters | 95.23% | 93.6 to 96.8 |
| Invented minus real | -3.20 | -5.5 to -1.0 |
| Change on the invented side | -3.07 | -4.5 to -1.8 |
| Change on the real side | +0.33 | -0.4 to +1.1 |

All ten seed scores match the file exactly. The ranges differ by about 0.1 point, from resampling.

**Demo settings.** I recomputed these from the saved predictions:

| Setting | Real requests answered | Right | Off-topic answered | Right, counting off topic |
|---|---|---|---|---|
| Careful (99.996%) | 339 of 600 | 100% | 34 of 1,100 | 94.8% |
| Balanced (99.98%) | 385 of 600 | 100% | 65 of 1,100 | 91.6% |
| Always answers | 600 of 600 | 94.3% | 1,100 of 1,100 | 47.2% |

- All of these match `demo_check.json` and the numbers inside the page.
- The 97% goal on invented messages does give 0.99996.
- The page's extra rule for unknown words changes none of these numbers.
- The example that fools it stays above the slider's maximum, so "whatever you choose" is true.

**Other checks**
- `check_numbers.py` on the README, playbook, validation report and data card: 0 numbers to look at.
- I compared the main README, playbook and validation figures with the results files, and the main, size, handover and attack charts with the README.
- Tests: 25 passed.
- Privacy scans: tracked files (569) and full history (919) both had 0 problems.
- History: 50 commits, all with the GitHub private address. No commit before the short README holds a `README.md`. None of the private files I searched for is tracked or in history. No remote, and the working tree is clean.
- Every commit id in backticks in the review log exists.

## What I could not check

- The demo in a real browser (browser tools were off limits). I relied on the Node test and the page's code.
- Retraining DistilBERT. I used its saved results.
- A clean clone, a fresh notebook run or the README steps. I read the saved notebook outputs only.
- [One line removed before publishing.]
- I did not open the wrong-label chart or re-read the message files.

My scripts are `_review_scratch/one.py` and `_review_scratch/demo.py`. I edited no project file.

Ready after fixes.
