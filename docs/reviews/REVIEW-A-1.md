# Independent review, Stage 1 (plan, code, round 1 messages)

**What I opened or ran**
- Read all 720 round 1 messages, every script, the tests, plan, decisions, progress, writer brief, round 1 quality file, sample cards and git history.
- Ran the 21 tests (all pass), `scan_public.py` on tracked files and on history (205 files, 0 problems each), and my own scripts in `_review_scratch/`.
- Did not open `docs/reviews/` beyond seeing in a listing that it is empty.
- Computed no real-test score. Real messages were read by code for overlap counts only.

## High

**H1. The plan says something untrue about when it was written.**
- Where: `docs/PLAN.md`, line 3: "Written and committed before any score on real messages existed."
- Evidence: the planning notes in the project rules file record real-test scores from Dec 22. They cover a similar network trained on the 1,200 real messages, the same with 10 per intent, and handover rates on the 600 and the off-topic set. `DECISIONS.md` item 3 admits this. The Experiment 1 "prediction" of about 94% for the reference is that known result.
- What does hold: no score for a model trained on invented messages exists. `results/` holds only the data counts, and `data/sealed/` is empty.
- Fix: write "before any model trained on invented messages was scored on real ones. A planning check had already scored a similar network trained on real messages (about 94%), so that figure is not a prediction." Carry this into the README and report.

**H2. The sealed attack set is not sealed, and the code will show it to the lead agent.** This is not a leak yet, because Experiment 6 has not started. Fix it before then.
- `check_round.py attack_b` prints 24 of its messages ("READ THESE").
- `previous_sets()` compares rounds 5 and later with `attack_b`, then prints the full text of any near copy, including the sealed message.
- `load_set("attack_b")` expects it in `data/invented/attack_b/`, beside the folders writers use. The project layout puts it in `data/sealed/`.
- The comparison is lopsided. Rounds 5 and 6 (the plain arm) are checked against `attack_b`. The repair set is checked only against `attack_a`. Near copies of the sealed test can be cleaned from one arm and stay unnoticed in the other, which favors repair.
- `attack_b` is never compared with `attack_a`, so the sealed set could overlap the diagnosis set.
- Fix: store `attack_b` in `data/sealed/`. For any comparison with it, print counts and the non-sealed ids only. Apply the same check to both arms. Report the `attack_a` and `attack_b` overlap as a count. Have a fresh agent do the 24-message read.

## Medium

**M1. The leak filter fails silently.**
- Where: `common.excluded_ids()` returns an empty set when `data/excluded_ids.json` is missing. It is missing now. Nothing checks that it covers newly written or rewritten messages.
- Evidence: my own count finds 4 round 1 messages that are exact or near copies of real ones (2 exact), and 14 of 2,880 templates (1 exact; 13 are in `flight_status`). Run today, all of them would stay in training.
- Fix: make `run_experiments.py` run the leak check first, or stop if the file is missing or older than any data file.

**M2. The real reference has overlap that the invented side does not.**
- Evidence: 18 of the 600 real test messages are near copies (overlap 0.8 or more) of a real training message, 2 of them exact. Invented near copies are removed; these stay. This helps the reference a little and slightly widens the reported gap.
- Fix: report the count, and add a side result for both models on the test messages without those 18. Fix that rule now, before scoring.

**M3. The tuning record will name settings that never ran.**
- Where: `tune()` with `min_updates=1000`.
- Evidence: on 2,592 messages, "15 epochs" actually runs 25, because `n_epochs` raises it. The same frozen "15" would run 15 passes on 8,640 messages. So `tuning.json` would mislabel trials, and the setting would mean different training at different sizes.
- Fix: save the passes actually run, and drop or replace the 15-pass option.

**M4. The same held-out messages choose the settings and the handover threshold.**
- Where: `tune()` and `calibration()` call `hold_out()` with the same seed on the same rounds, so in Stage 2 the travel messages are identical. 18 small-network settings are picked on them first.
- Effect: confidence can look better than it is there, which pushes the threshold too low. That would blur the main handover question, whether a threshold chosen on invented data holds for real people.
- Fix: use separate held-out parts. At minimum, disclose it.

**M5. Experiment 1 mixes two causes.**
- Evidence: it compares 2,880 or more invented messages with 1,200 real ones. The difference reflects both source and size. The plan does not say so.
- Fix: add one run on 1,200 invented messages (100 per intent, seeded), or state the limit beside the number.

**M6. The "hard" messages lean on two repeated moves the skeleton check cannot see.** The messages do not look script-made, and most sound like different people. But a rough pattern search, plus reading, finds:
- "X is done, now Y" (upper bound 48 hits, 30 of them hard; a few hits are not this move). Examples: `book_flight-055`, `book_hotel-026`, `car_rental-020`, `carry_on-024`, `travel_suggestion-009`.
- Waving away another intent (about 29 hits, 20 hard). Examples: `carry_on-015`, `carry_on-037`, `travel_alert-025`, `travel_suggestion-038`, `travel_suggestion-050`, `cancel_reservation-013`.
- About 67 messages open as if mid-conversation ("and", "or", "thanks", "ok so"). That habit comes from the card.
- Fix: from round 2, tell writers to limit each move to about 2 per batch and find other ways to be hard. Report these counts in the quality file.

**M7. The cards reuse the same 60 people in every batch.**
- Evidence: each person type appears once in every batch, 144 times over the 12 plain rounds. The traces already recur across intents: dogs in 9 of 12, small children in 11, sports teams in 9, film or camera gear in 9.
- Effect: more rounds may add less variety than the count suggests, which would flatten the size curve in Experiment 3.
- Fix: the cards were fixed before any real score, so a documented change now is still clean. Widen the list, or let writers treat a third of the slots as "no particular person". Otherwise list it as a known limit.

**M8. The rule for "better" ignores seed luck.**
- Where: `compare()` averages over seeds, then resamples test messages only. `pair()` records whether every seed agrees, but the verdict does not use it. The plan discloses luck in who wrote the messages, but not luck in training.
- Also, Experiment 6 makes 12 comparisons without naming which one decides.
- Fix: say "higher" only if the range excludes zero and the gap is larger than the seed spread. Name the small network on `attack_b` and on the 600 real as the two deciding comparisons.

## Low

- **L1. Unrecorded rewrites.** `_scratch/f1.json` and `f2.json` show 4 lead rewrites in round 1 (`confirm_reservation-043`, `confirm_reservation-028`, `restaurant_reviews-026`, `book_flight-053`). The quality file has no note of them. Add one.
- **L2. Decisions 5 and 6.** `DECISIONS.md` is public. Item 5 tells readers a private folder exists on the machine. It does not name it, but cut it to "one command was blocked and not retried". Keep item 6, the read outside the project folder, and repeat it in the morning report.
- **L3. "Three separate voices"** (decision 1). All writers are the same model. Say "three separate writers".
- **L4. Experiment 4 needs one sentence of context.** By the project's own check, 791 of 2,880 templates are near copies of another in the same intent, and one skeleton reaches 3.75% of an intent. That is what templates do, but it means 144 patterns, not 2,880 independent sentences. The templates also have no hard or edge mix.
- **L5. Possible crash in Experiment 5.** `handover_scores` returns `None` when nothing is answered, and `np.mean` over that fails. Unlikely at the chosen thresholds. Use NaN and count the cases.
- **L6. `data/sealed/` is not ignored by git.** A broad `git add` in Stage 2 would publish the flip key and the saved predictions early.
- **L7. `requirements.txt`** lists `jupyter` without a version.

## Labels

I agree with nearly all 720. The ones I question:
- `r01-travel_alert-014`: "or maybe Laos, if the flooding's over there" reads as choosing a destination.
- `r01-travel_alert-046`: "lets do egypt instead" could be a booking or a suggestion.
- `r01-travel_alert-036`: "Is Benghazi all right?" is borderline.
- `r01-restaurant_reservation-030`: "or a table outside?" does not stand on its own.
- `r01-restaurant_reviews-022`: names no restaurant, so it cannot be answered alone. Borderline.

## Clean, with what I checked

- **Messages:** 720 valid, difficulty matches the card on every slot, only 6 of 720 clearly miss the card's length. No sign of a script. I cannot prove how they were written.
- **Leaks so far:** the plan and experiment code were committed together, with no scores or saved predictions in the project. Scratch scripts only time models on invented or template data. The cards were committed before the messages.
- **Scoring code:** accuracy, near-copy overlap, flips, five-fold ranking and equal weighting of off-topic do what the plan says. My own paired bootstrap on made-up scores matched `compare()` (0.025 to 0.110 against 0.023 to 0.110).
- **Public safety:** no employer, bank, machine name, local path, personal data or secret in tracked files. I also searched for university and course terms and found only ordinary uses inside messages and cards.

## Not checked

- The notebook, README, playbook, validation report and resume bullets do not exist yet.
- `make_demo.py`, `make_figures.py` and `demo_template.html` appeared uncommitted while I worked. I did not review them.
- I did not train the fine-tuned model.
- I could not check whether invented restaurant names match real ones. Several are generic enough that they might (`Lotus Garden`, `Harbor Shack`, `Corner Pho`).

**Verdict: ready after fixes.** H1, M1, M3 and M4 should be fixed before the first real-test score, and H2 before any attack message is written.
