REVIEW B-2 (independent, Stage 2). Files read as of about 02:00 to 02:15. HEAD moved during the review (0050e53, then efb830e).

## Findings

**1. HIGH. The headline does not survive a comparison at equal size.**
- **Where:** README first bullet ("invented data did about as well as real data") and section 2 ("no clear difference"); figure 1; MORNING-REPORT row 2; the portfolio, resume and LinkedIn texts; VALIDATION-REPORT ("How close is it"). The validation report's "message for message, real data was better" names only the small network.
- **Evidence:** the three equal-size fine-tuned runs now exist (`data/sealed/preds/fine__plain1200__s0..2.npz`; the last one finished at 02:11). My own code gives:
  - 1,200 invented: 95.7%, 94.3%, 95.8%, mean 95.3%.
  - 1,200 real: 98.7%, 97.7%, 98.3%, mean 98.2%.
  - Difference: -2.9 points, 95% range -4.3 to -1.6. The largest gap between runs is 1.5 points, so your planned rule calls this a **clear** loss.
- So "about as well" holds only because the invented side had 2.4 times as many messages. The README mentions the ratio but not what it hides. `exp2_knows_english.json` had no equal-size result when I read it.
- **Fix:** rerun `exp2` and put the equal-size number in the first screen, for example: "With 2.4 times as many messages, invented data came within 0.7 points, no clear difference. With the same number, it was 2.9 points behind, a clear gap." Carry it into every file above and playbook step 4.

**2. HIGH. A large result sits in the results files and is reported nowhere: models trained on real messages do badly on the invented ones.**
- **Evidence:** `exp5_handover.json`, `accuracy_on_held_out_invented`:

| Trained on real, 1,200 | On held-out invented | On real |
|---|---|---|
| Small network | 60.1% | 94.9% |
| Fine-tuned model | 69.7% | 98.2% |

- I retrained the small network with my own code. It scored 57% to 59% on all 2,876 invented messages.
- The two kinds of messages are therefore very different. The invented set is much harder or more varied than the test.
- **Why it misleads:**
  - Playbook step 1 says "a test made of invented messages came close here". That is true only for models trained on invented messages. The same test would rate your best model (98.2%) at about 70%.
  - The "Real" rows in the README handover table use thresholds chosen on invented messages, where those models are only 60% to 70% right. "Models trained on real messages did a little better" does not mention this handicap.
- **Fix:** report it in README section 1 or Limits, the validation report and the data card. Rewrite playbook step 1. Add one line under the handover table. Do not claim a cause; difficulty mix, style and topic range are not separated here.

**3. MEDIUM (close to High). The handover headline is a rule added after the real scores were seen, and the first screen does not say so.**
- **Where:** README bullet 2. It presents 86% and 94.7% as the result, and the frozen planned rule as a rounding slip ("Rounding that same setting..."). The order was the reverse: steps of 0.01 were the plan. Section 5, the validation report and the figure do disclose it. The portfolio, resume and LinkedIn texts and playbook step 5 do not say the second rule was unplanned.
- **Wording:** "carried over" and "Mostly" are generous. The fine-tuned model reached 94.7% (range 93.6% to 95.8%), and two of three runs fell under 95%. When I redrew the invented messages used to choose the threshold, 76% of redraws gave under 95% on real messages (5% to 95% of redraws: 90.5% to 96.7%).
- **Fix:** "Our planned rule failed. A finer rule, added afterward, came close to the goal: 94.7% against 95%." Say "added afterward" wherever the 84% to 87% figures appear.

**4. MEDIUM. The small network's redraw range is understated.**
- **Where:** README section 5 and the validation report, "about 30% to 70%".
- **Evidence:** for seed 2 the results file shows 13% to 70%. My redraw, pooled over seeds, gives 27% to 69% (5% to 95%) and 13% to 70% (95% range). In 29% of redraws the small network missed 95% on real messages.
- **Fix:** "from under 30% to about 70%, and as low as 13% in one run", and say which range it is.

**5. MEDIUM. The demo runs on the setting that failed and does not say so.**
- **Where:** `docs/index.html`, note at the bottom.
- **Evidence:** it opens at 99, the planned threshold. It reports 71% answered, 99% right and 7% off-topic answered, but not that 89.9% of answers were right overall (seed 0) against a goal of 95%. "Tested at this setting" also stays on screen after the visitor moves the slider.
- **Fix:** "Tested with the slider at 99...", plus the overall figure and the missed goal.

**6. LOW. "Identical training runs"** (README, playbook, MORNING-REPORT, FOR-PAULO). They differ in random seed. Say "three runs that differ only in their random start".

**7. LOW. The credit for finding the rounding problem may be too simple.** README and MORNING-REPORT credit the reviewer. DECISIONS entry 19 (commit 45d7f53, 01:33:58) already says 0.01 "is too coarse", before the commit that holds Review B-1 (01:44:46). I did not open the reviews, so I cannot say which came first. If the lead saw it first, say that the reviewer showed how much it mattered and how to fix it.

**8. LOW. Notebook.** Section 7 (backpropagation) is clear. Sections 4 and 8 have the densest code; section 7 tells students they can skip the code, and those two should as well. In section 6 the curve stops at 0.98, while the text suggests 0.99 and 0.999, which is where the change happens.

**9. LOW. Messages.** Labels I would question, all mild: `r04-flight_status-006` (whose suitcase, or the plane?), `r01-car_rental-055` (rules rather than renting), `r04-carry_on-050`, `r02-cancel_reservation-011`. The last two are already disclosed. Invented restaurant names lean on a few words (Copper, Lantern, Kettle).

## What I checked and found clean
- **Numbers:** from the saved predictions, with my own code, I matched the Experiment 1 and 2 means, ranges and differences, the Experiment 4 scores, the 720-message fine-tuned score, the small-network 1,200 comparison, and the unrounded handover results for every seed. Three small networks I trained myself on the invented data scored 92.3% to 92.8%, and on real data 94.7% to 95.2%. `check_numbers.py` found 0 mismatches (it cannot catch missing results such as 1 and 2).
- **Messages:** I read 240 plain messages (5 per intent per round, all difficulties) and 40 off-topic ones. They sound varied. The commonest two-word opening appears 26 times in 2,880, and I saw no sign of a script.
- **Leaks:** the plan's last change was 21:46 and the settings were committed at 23:02, both before the first real result (file stamped 23:12). The code chooses settings and thresholds on invented messages only. The writer briefs hold no real message or score. Separation is by instruction only, as disclosed.
- **Tests:** 25 passed with `ROUNDS=4`.
- **Public safety:** no real messages, sealed files or private morning files are tracked, and there is no remote. The history scan found 0 problems except the author email, already listed for Paulo. The tracked-file scan first flagged one private word in `round_06/book_hotel.jsonl` line 46, then reported 0 problems on a later run.

## Not checked
- The demo in a real browser, the notebook's download path, a fresh notebook run (I read its saved outputs), and a clean clone.
- Experiment 7 was not recomputed; I read its results file and its 20 hardest messages.
- `docs/reviews/`, `attack_a` and `attack_b` were not opened. `leak_check.py` and one test path may load them in code.
- One of my commands was moved to the background and its output was saved outside the project folder. I did not open that file, and reran the work with output in `_review_scratch/b2/`.

**Verdict: ready after fixes** (1 and 2 before anything is published).
