STAGE 1 REVIEW, second look. No High findings. The plan and the scoring code mostly agree. The Medium items should be fixed before the first real-test score.

## Findings

**M1 (Medium). The tuning messages can leak into the threshold set.**
- Where: `scripts/assemble.py`, `tuning_split()`, `threshold_split()`, `hold_out()`.
- Problem: the plan says the 10% that chose the settings "is never used to choose the handover threshold". The code does not store which messages those were. It recomputes the split each time from `load_rounds()`, which first drops `data/excluded_ids.json`. That list is rebuilt on every run and will grow when the sealed attack set exists. `hold_out` samples from the sorted list, so one dropped id shifts the draw.
- Evidence: I simulated 2,880 ids.

| Ids dropped | Tuning messages no longer recognized (of 288) | Real tuning messages now in the threshold set |
|---|---|---|
| 1 | 13 | 6 |
| 5 | 40 | 9 |

- `test_threshold_and_settings_use_different_messages` misses this because both splits see the same rows.
- Fix: have `tune()` save its held-out ids in a results file and have `threshold_split()` read them. Or pick held-out messages by a hash of the id. Add a test that excludes one id between the two calls.

**M2 (Medium). Nothing enforces "settings first, tuning runs once".**
- Where: `scripts/run_experiments.py`.
- Problem: if `results/settings.json` is missing (it is missing now), `exp1` to `exp7` run on the defaults in `train.py` and print real scores. `tune` can also be rerun later and will overwrite the frozen settings without warning.
- Fix: every experiment stops if the file is missing, and `tune` refuses to run if it exists. Commit `settings.json` and `tuning.json` before the first real score, so git proves the order.

**M3 (Medium). Two figure titles can claim more than the project's own rule allows.**
- Where: `scripts/make_figures.py`.
- `size_curve` writes "beat" or "do not beat" from the raw means. The pair it names (fine-tuned on 720 against small on all) is never compared in `exp3`, so there is no range or verdict behind the word.
- `handover_chart` always says "Asked for 95% right on invented messages, the fine-tuned model delivers...". It never checks `reached_target_on_every_seed`. If the target is not reached, the title misleads.
- Fix: add that pair to `exp3` and use its verdict, as `repair_chart` does. Change the handover title when the target was missed.

**M4 (Medium). The writer brief is not frozen before real scores exist.**
- Where: `docs/PLAN.md`, `docs/briefs/writer.md`.
- Problem: rounds 5 to 12 are written after the lead agent has seen Stage 2 real scores. The plan freezes message text and settings, but not the brief. The brief has already changed once, properly, before any score. A later edit would be a route from real scores to training data.
- Fix: say in the plan that the brief and the cards for rounds 5 to 12 are frozen from the first real score. Record the commit. Only the automatic "openings to avoid" list may change.

**M5 (Medium). A personal email address is in the public history.**
- Where: the author field of all four commits holds a personal mailbox address.
- Problem: `scan_public.py --history` reads commit messages (`%B`) but not author or committer fields, so it reports 0 problems. A push would publish the address.
- Fix: scan `%an %ae %cn %ce`. Do not rewrite history tonight. Put it at the top of `PUSH-CHECKLIST.md` for Paulo to accept or change.

**M6 (Medium). One extra comparison in Experiment 6 will be biased.**
- Where: `exp6`, the `base_repair` minus `plain2880` differences on `attack_a` and `attack_b`.
- Problem: attackers keep messages that fool the base network, so the base score on those sets is low by construction. Any retrained network looks better. The deciding comparison (repair against plain, same size) is fair on this point.
- Fix: say this next to the base-only bar and in the JSON note, and make no "repair improved on the base" claim from it. Report how `base_plain` moves against the base as the yardstick.

**M7 (Medium). Sealing rests on instructions, not on access.**
- Writers, attackers and the diagnosis agent share one folder with `data/real/`, `data/sealed/`, `results/` and later the README with real scores.
- `data/excluded_ids.json` also names the invented messages that match a real one. With the message files, that reveals the approximate text of a few real messages.
- `DECISIONS.md` item 3 covers only the auto-loaded rules file.
- Fix: state plainly in `docs/AGENTS.md` and the README limits that the separation was by instruction. Name `results/`, `data/sealed/`, `data/real/` and `excluded_ids.json` as off limits in each prompt.

**M8 (Medium). Some round 1 labels are weak, or the message does not stand alone.** I read all 720. The labels are otherwise good.
- Disagree, two careful people could differ:
  - `r01-travel_alert-051` ("Guests flying in Friday, blizzard warning for Turku") could be `flight_status`, and it asks nothing.
  - `r01-travel_alert-004` (train rerouted, unrest) states news and asks nothing.
- Does not stand alone: `r01-restaurant_reviews-049` ("and their goulash, good?"), marked easy.
- Difficulty wrong, label acceptable: `r01-car_rental-041` (hand controls) is marked easy but contains no request.
- Fix: rewrite these four by hand before tuning, or list them in the data card.

**L1 (Low). Round 1 has a recognizable house style.**
- No sign of a script, and the voices do differ. But many messages are small comic stories with a twist, and 36 of 720 open mid-conversation (and, or, so, because, but, then, actually).
- Hard messages often use "X is done, now Y". Examples: `book_flight-054`, `book_flight-055`, `car_rental-020`, `book_hotel-026`, `travel_suggestion-009`.
- The revised brief targets this. Check that round 2 really changes, and name it as a limit in the data card.

**L2 (Low). `attack_b` is never compared with real messages.** `leak_check.py` compares `attack_a` with the real ones but uses `attack_b` only as a reference. The plan says any invented message. Fix: count `attack_b` copies too, counts only.

**L3 (Low). `try_network.py` points to `models/small_base.npz`, which no script creates.** `make_demo.py` saves only `small_handover.npz`. Fix: add a scripted, seeded way to build the attackers' network, and record that it is one seed.

**L4 (Low). Bootstrap count.** The plan says 10,000 resamples. `exp5` uses 2,000. Change one of them.

**L5 (Low). The "clear difference" rule is not equally strict for both models.** It uses the gap between best and worst seed, which tends to grow with the number of seeds: 5 for the small network, 3 for the fine-tuned one. Always print the range next to "no clear difference", so a real but small effect is not hidden.

**L6 (Low). The demo has a rule the tested model lacks.** The page hands over when it knows none of the words. `exp5` does not. Mention it, or apply it in both places.

**L7 (Low). A PASS can go stale.** `last_round()` trusts the word PASS in the quality file, but `rewrite.py` can change messages afterward. Rerun `check_round.py` after every rewrite.

## What I checked and found clean
- **Messages:** all 720 of round 1 read. Difficulty matches the card in all 720 places, and length falls in the card's band for 640. I found no brand I recognized, but I could not check offline whether any invented restaurant name exists.
- **Leak filter:** my own overlap code finds the same 4 round 1 ids that the project removed. The figure of 18 real test messages that nearly copy real training messages also matches.
- **Cards and templates:** rerunning the generators in memory reproduces all 144 cards for rounds 2 to 12 and off-topic, and all 2,880 template messages, exactly. Cards contain no message text.
- **Scoring code, by reading:** accuracy, paired bootstrap, equal weighting of travel and off-topic, threshold choice on invented data only, 5-fold loss ranking, and a vocabulary built from training text only. All match the plan apart from the items above.
- **Order in git:** the plan was committed at 21:33 and revised at 21:40. No prediction figure changed, and the "known from planning" note was added openly. `results/` holds only counts, so there is no sign of an earlier real score.
- **Sealing in git:** `data/real/` and `data/sealed/` are ignored and untracked. `check_round.py` hides text for `attack_b`.
- **Public safety:** the scan reports 0 problems on 212 tracked files and 372 historical blobs. No remote is set.
- **Tests:** the 21 tests in `tests/test_checks.py` pass.

## Not checked
- `tests/test_models.py`: not run, because it trains a small network and I was told not to train.
- No accuracy was recomputed, since none exists yet.
- Round 2, `docs/reviews/`, and the notebook, whose builder script is still uncommitted.
- My scripts are in `_review_scratch/`, which git ignores. I edited no project file.

Verdict: ready after fixes.
