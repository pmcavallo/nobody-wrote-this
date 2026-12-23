# Review log

Every finding, what was done about it, and why. Reports are saved word for word next to this file.

The README was much longer when these reviews were done. It was cut on Dec 23. Where a report or a row names a README section, the same result is now in the [validation report](../VALIDATION-REPORT.md) or in `results/`.

The reviewers read the private version of the project, which holds all the messages. They are not published, so a report can name a file or a message that is not here.

Commit ids changed on Dec 23, when the author address was replaced, and again when the messages were taken out. The ids in this log are the ones in this repo. REVIEW-B-2 quotes three old ones: `efb830e` is now `f03403a`, `45d7f53` is now `ffe2a7e`, and `0050e53` is now `621948f`.

## Review A, reviewer 1 (Stage 1)

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| H1 The plan said it came before any real score | High | adopted | `0ba41a6`: the plan now says a planning check had scored a similar network on real data |
| H2 The second attack set was not sealed | High | adopted | `0ba41a6`: moved to the sealed folder, scripts show counts only, both training arms get the same filter, a separate agent will read the sample |
| M1 The leak filter could fail silently | Medium | adopted | `0ba41a6`: the check runs before every experiment and training stops if its list is missing |
| M2 Real test messages that copy real training | Medium | adopted | `0ba41a6`: Experiments 1 and 2 also report scores without those 18 |
| M3 Tuning record named passes that never ran | Medium | adopted | `0ba41a6`: 15 passes dropped, the passes really run are saved |
| M4 Same held-out messages for settings and threshold | Medium | adopted | `0ba41a6`: two separate parts, with a test |
| M5 Experiment 1 mixes source and size | Medium | adopted | `0ba41a6`: added a run on 1,200 invented messages |
| M6 Two repeated moves in hard messages | Medium | adopted in part | `0ba41a6`: writer brief changed from round 2. No automatic count, because the reviewer's own search had false hits |
| M7 Same 60 people on every card | Medium | adopted | `0ba41a6`: cards for rounds 2 to 12 made again with about 120 kinds of people and a third with none |
| M8 The word "better" ignored seed luck | Medium | adopted | `0ba41a6`: a difference must also be larger than the seed spread. Deciding comparisons named for Experiment 6 |
| L1 Unrecorded rewrites | Low | adopted | `0ba41a6`: listed in the round 1 quality file |
| L2 Wording of two decisions | Low | adopted | `0ba41a6` |
| L3 "Three separate voices" | Low | adopted | `0ba41a6` |
| L4 Context for the templates | Low | adopted | `0ba41a6`: added to the plan |
| L5 Possible crash in Experiment 5 | Low | adopted | `0ba41a6` |
| L6 Sealed folder not ignored by git | Low | adopted | `0ba41a6` |
| L7 jupyter without a version | Low | adopted | `0ba41a6` |
| Labels: 5 messages | Low | adopted | `0ba41a6`: all five rewritten |

## Review A, reviewer 2 (Stage 1)

No High findings, so Review A closed after two reviewers.

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| M1 Tuning messages could leak into the threshold set | Medium | adopted | `c918aa7`: the split is drawn before anything is left out, with a test |
| M2 Nothing enforced "settings first" | Medium | adopted | `c918aa7`: experiments stop without settings, tuning refuses to run twice |
| M3 Two figure titles could overclaim | Medium | adopted | `c918aa7`: titles use the tested verdict |
| M4 Writer brief not frozen | Medium | adopted | `c918aa7`: the plan freezes the brief and cards from the first real score |
| M5 Personal email address in the commit author field | Medium | adopted | `c918aa7`: the history scan now shows it. History was not rewritten. It is a question for the owner in the push checklist |
| M6 Biased extra comparison in Experiment 6 | Medium | adopted | `c918aa7`: noted in the plan, the results file and the figure |
| M7 Sealing by instruction, not by access | Medium | adopted | `c918aa7`: stated in the decisions, and later in the agent page and limits |
| M8 Four weak messages in round 1 | Medium | adopted | `c918aa7`: all four rewritten |
| L1 House style | Low | adopted | named as a limit in the data card |
| L2 Sealed set never compared with real messages | Low | adopted | `c918aa7` |
| L3 No script makes the attackers' network | Low | adopted | `c918aa7`: `run_experiments.py attacker_net` |
| L4 Bootstrap count | Low | adopted | `c918aa7`: 10,000 everywhere |
| L5 The clear-difference rule is stricter with more seeds | Low | adopted | ranges are always printed next to the verdict |
| L6 The demo has an extra rule | Low | adopted | `c918aa7`: said on the page and in the decisions |
| L7 A PASS can go stale | Low | adopted | checks rerun after every rewrite |

## Review B, reviewer 1 (Stage 2)

All changes are in the commit "Correct the handover finding and other Review B points" unless another is named.

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| H1 The scattered handover rates come from rounding the threshold to 0.01 | High | adopted | Checked with our own script: true. The planned result stays, `results/exp5b_finer_threshold.json` sits next to it, and every document and the figure now name the rounding as the cause |
| H2 "Never reached 95%" is a rounding effect too | High | adopted | Same. The demo slider now goes to 99.9 |
| M1 "Invented tests gave the wrong picture" is not supported | Medium | adopted | Both models reported, no clear gap. Playbook and notebook reworded |
| M2 Handover results of the models trained on real messages were missing | Medium | adopted | Added to the README table |
| M3 The headline compares 2,876 invented with 1,200 real messages | Medium | adopted | Counts shown everywhere. A fine-tuned run at equal size was added to Experiment 2 |
| M4 The equal-size gap was understated | Medium | adopted | README and validation report say every real run beat every invented run. The planned verdict stays |
| M5 "Worth more than any other change" is false | Medium | adopted | Playbook corrected |
| M6 Random label mistakes are the easy kind | Medium | adopted | Believable mistakes added to Experiment 7 and reported: 69.6% instead of 91.3% |
| M7 Reading of the 20 hardest messages not reported | Medium | adopted | README and data card |
| M8 Morning files missing | Medium | adopted | They were written while the review ran. The teaching answer was added |
| L1 Seven debatable labels | Low | declined | Real people also leave things implied, and message text is frozen since the first real score. Two are named in the data card |
| L2 House style | Low | adopted | Already a known problem in the data card |
| L3 "Are public" before the push | Low | adopted | Marked as a line to add after the push |
| L4 Plain `pytest` collects the scratch clone | Low | adopted | `pytest.ini` |
| L5 The number check is weak | Low | adopted | Never presented as proof of the claims |
| L6 Notebook sections 7 and 8 | Low | adopted | A line says the code can be skipped, and why five networks are trained |

## Review B, reviewer 2 (Stage 2)

Changes are in the commits "Round 8, Review B-2, Experiment 2 at equal size" and "Answer Review B-2".

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 The headline does not survive a comparison at equal size | High | adopted | Recomputed: 95.3% against 98.2%, a clear gap of 2.9 points. In the first bullet of the README and every other document |
| 2 Models trained on real messages do badly on invented ones, and no document said so | High | adopted | 60.1% and 69.7% reported in the README, playbook, validation report, data card and morning report. Playbook step 1 rewritten |
| 3 The finer handover rule was added after real scores were seen, and short texts did not say it | Medium | adopted | "Added afterward" everywhere. "Our planned rule failed" on the first screen |
| 4 The small network's redraw range was understated | Medium | adopted | "As low as 13% in one" |
| 5 The demo starts on the setting that failed and did not say so | Medium | adopted | The page says which setting was tested and that it misses the goal |
| 6 "Identical training runs" | Low | adopted | "Differ only in their random start" |
| 7 Credit for finding the rounding | Low | declined | The lead wrote decision 19 after reading its own results and called the step "too coarse", but still blamed the invented data. The reviewer proved the cause. "Showed" replaces "found" |
| 8 Notebook sections 4, 6 and 8 | Low | adopted | "You can skip the code" added, and the curve now reaches 0.999 |
| 9 Two more mild label questions | Low | declined | Message text is frozen since the first real score, and both labels can be defended |

## Review B, reviewer 3 (Stage 2, the last one allowed)

Finding 1 was fixed in the commit "Review B-3 and a check on harder wording". The rest was answered in the final rewrite on all 12 rounds. Many of the numbers the reviewer quoted have changed with the larger data. The review is closed.

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 "Ranked the best model last" is false | High | adopted | The claim is gone. Playbook step 1 now rests on one number that holds: 55.5% on invented against 94.9% on real |
| 2 "Make up for it with more" is half true | Medium | adopted | At full size the small network caught up too. The README says how many times more data each model needed |
| 3 The planned rule was safe but wasteful for the fine-tuned model | Medium | adopted | True on 2,876 messages. At full size it misses the goal for both models, and the documents report that |
| 4 The drafts hide that the finer rule came later | Medium | adopted | Every document says it was added when real scores were known, and gives the goal |
| 5 The same evidence read two ways | Medium | adopted | The planned verdict is in the validation report. The every-run fact is reported for Experiment 4 too |
| 6 No range in Experiment 4, and "as well" is too strong | Medium | adopted | Ranges printed. New check on trickier wording: 88.3% against 64.2%. The advice is limited to short, clean requests |
| 7 The reverse test is explained by guesswork | Medium | adopted | Split by difficulty reported, with the 40% |
| 8 Playbook step 1 shows only one model | Medium | adopted | Rewritten, see 1 |
| 9 "Real" not explained at first use | Medium | adopted | One sentence in each document |
| 10 The repo does not reproduce the README | Medium | adopted | Everything was run again on all 12 rounds, and the clean clone was repeated |
| 11 Results missing from the documents | Low | adopted | Scores without the 18 near copies, always-answer baseline, all flip draws |
| 12 "More requests answered" is not clear | Low | adopted | Removed |
| 13 Sensitivity to the sample | Low | adopted | The old figures are gone. The README says the setting has to be chosen again after retraining |
| 14 Overlapping ranges | Low | adopted | The range of the difference is shown |
| 15 Unsupported phrases | Low | adopted | Removed |
| 16 Attack mentioned before it was reported | Low | adopted | Experiment 6 is now reported |
| 17 Notebook wrong-label section | Low | adopted | A line says the random draw differs from the README |

## Review C, reviewer 1 (Stage 3)

Changes are in the commit "Answer Review C-1".

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 The 80% is mostly our coarse steps, not real people | High | adopted | First screen, section 5, playbook, validation report, figure and drafts now rest on the finer rule and say the planned rule failed on invented messages too. New column for invented messages |
| 2 "Seven times as much" is contradicted by our own runs | High | adopted | 3.6 times, with the comparison saved in `results/exp3_how_many.json`. "No clear difference" is no longer called a match |
| 3 Wrong cause for the handover result | Medium | adopted | The README says that models trained on real messages scored above the goal with settings chosen on the same invented messages |
| 4 Sealed files still ignored | Medium | adopted | Committed: sealed attack set, flip key, errors, large-model labels and saved predictions. None holds a real message. The attacker's unchecked drafts stay out |
| 5 Arguable label in the main teaching cell | Medium | adopted | Another mistake, picked by hand, and the notebook says so |
| 6 Two statements that do not hold across results | Medium | adopted | Both removed. Runs shown in the table. The changed messages for choosing the setting are named as a possible cause |
| 7 Every small-network run was a little higher | Low | adopted | Said in the README and playbook |
| 8 The two attack sets are relatives | Low | adopted | Said in the README, playbook and validation report |
| 9 Author email, and 8,640 in no results file | Low | adopted | The email is question 1 in the push checklist. The total is saved |

## Review C, reviewer 2 (Stage 3)

Changes are in the commit "Answer Review C-2".

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| H1 The handover finding reversed between two versions | High | adopted | 97.3% and then 91.8% in the first screen, section 5, playbook, validation report and drafts. The lesson is now "you cannot tell without real messages, check after every retraining". The gap between real and invented is saved in `results/exp5b_finer_threshold.json` |
| H2 Playbook step 1 rests on the wrong evidence | High | adopted | Rewritten: the invented test was roughly right about accuracy. Reported in the README and validation report too |
| M1 "Trickier wording" is the wrong name for that test | Medium | adopted | Now "more messages from our own AI writers", with the bias and the 55.5% next to it |
| M2 Few answers behind the rows trained on real messages | Medium | adopted | Counts given. "Too close to call" is used both ways |
| M3 More plain data also helps against attacks | Medium | adopted | 68.1% and 73.1% reported |
| M4 The notebook leaves out the 95% measure | Medium | adopted | Fourth line printed and added to the exercise |
| L1 to L5, L7 Wording | Low | adopted | As suggested |
| L6 Portfolio text too long | Low | adopted | Shortened |
| L8 Author email | Low | adopted | Question 1 in the push checklist |

## Review C, reviewer 3 (Stage 3, the last one allowed)

Changes are in the commit "Answer Review C-3". The review is closed. No reviewer has checked these last fixes.

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 "Passed on invented messages" is true by construction | High | adopted | "Set to give 95%" everywhere, figure title included. New check in `results/exp5c_unseen_invented.json`: on unseen invented messages the rule misses its goal in 49% and 52% of the tries. The README says the rule has no margin and that the ranges are too narrow |
| 2 The invented test is right only for models from the same writers | Medium | adopted | README, playbook step 1, validation report and notebook. The 69.3% is reported |
| 3 The planned rule in the earlier version | Medium | adopted | 97.8%, with 20%, 30% and 84% answered alone, is in the README, playbook and validation report |
| 4 The cause can be tested | Medium | adopted | The README points to the reviewer's quick check. Its numbers are in the review, because they had no range |
| 5 Less favorable half of the fine-tuned repair result | Low | adopted | Added |
| 6 README does not say how the predictions did | Low | adopted | Two misses named |
| 7 "5% to 6%" is too broad | Low | adopted | Limited to the models trained on all invented messages |
| 8 Loose labels | Low | declined | Message text is frozen since the first real score. The data card names them |
| 9 Author email | Low | adopted | Question 1 in the push checklist |

## Review D (Dec 23, one reviewer, after the README and demo were reworked)

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 The "yes" rests on the model that had read human English | Medium | adopted | The opening says that model knew English from human writing |
| 2 "Outside check" against "no outside person" | Medium | adopted in part | Now "a separate check with its own code". It was done by Claude in a separate chat, not by a person |
| 3 The 4.7 points had no caveat | Medium | adopted | Finding 1 leads with 2.9 and says that 4.7 varied with the messages drawn |
| 4 One-letter words missing where the tie is repeated | Medium | adopted | Added to the table row in the validation report and to playbook step 4 |
| 5 What "right" counts in the handover finding | Medium | adopted | Said in finding 2 |
| 6 Two names for one model | Low | adopted | "Fine-tuned" added to the table header |
| 7 Steps out of order | Low | adopted in part | Step 3 says the predictions were saved first and that the same 600 messages tested every version. The order of the steps stays |
| 8 "Without them" is loose | Low | adopted | "With as many ordinary ones" |
| 9 The demo leaves out when the rule was added | Low | adopted | Said on the page and in decision 32 |
| 10 `LICENSE` does not state the limit | Low | adopted in part | `data/README.md` now covers the messages wherever they appear. `LICENSE` stays plain MIT, as Paulo decided |

This review is closed. No second reviewer checked these changes.

## Review E (Dec 23, one reviewer, on this public version)

| Finding | Severity | Decision | What changed |
|---|---|---|---|
| 1 Models trained on real messages can be retrained | Medium | adopted | The limit now names the models that learned from invented messages |
| 2 Only the main table can be checked | Medium | adopted | "Main table" or "main scores" everywhere. The validation report names what must be taken on trust |
| 3 One script can make the batch cards again | Medium | adopted in part | Decision 33 says so. The script stays, because the cards hold no message text |
| 4 The networks hold words and word pairs | Low | adopted | Said in `data/README.md` |
| 5 What is missing is not in one place | Low | adopted | Listed in `data/README.md`. The plan names the private version |
| 6 The script did worse on AI-written messages | Low | adopted | Added to finding 3 in the README. The home advantage is explained in the validation report |
| 7 Small polish | Low | declined | The second screenshot stays unlinked. The empty commit stays, so the history keeps every step |

This review is closed. No second reviewer checked these changes.
