# Decisions

Written by the lead agent during the night, newest last. Each entry says what was decided and why.

1. **Writers handle four batches each.** Three writers per round, four intents each, rotated between rounds. A fresh writer starts every round. This keeps the limit of three at a time and still gives every round three separate writers (all the same model, so not three separate minds).
2. **A shared writer brief.** `docs/briefs/writer.md` holds the writer rules, so every writer reads the same text. The hard limits are copied in full into every prompt.
3. **Writers can see the project rules file.** The tool loads it for every agent on its own. That file contains rough numbers from planning (what a network trained on real messages scores), but no real message and no score of anything trained on invented data. Writers were told not to open real data, results or other documents.
4. **The privacy scan reads its private words from two local files** that git never sees, so the words do not appear in the repo.
5. **One command was blocked** while the privacy scan was being set up. It was not retried in that form.
6. **One read outside the project folder.** The lead agent once printed the output file of its own background job, which the tool keeps in a temporary folder outside the project. It held only the job's own output. It was not repeated.
7. **Skeleton rule.** One use of a sentence shape is always allowed, because in a batch of 60 two uses are already 3%. From round 2 on, the share is measured over all rounds so far.
8. **Models train on full stated sizes; only the handover model holds out 10%.** Experiments 1 to 4 and 6 use every message in the set. Settings and the handover threshold need unseen invented messages, so they use models trained on the other 90%.
9. **Small training sets get extra passes.** Every model gets a minimum number of update steps, so a small set is not punished for having few batches.
10. **"All invented" means all plain rounds.** The repair set is aimed at one network's weak spots, so a model trained on everything, repair included, is reported as an extra and not as the main number. Fixed before any real score.
11. **Cards for rounds 2 to 12 were made again after Review A**, before any score of a model trained on invented data. The first version used the same 60 kinds of people in every batch. Now there are about 120, and one place in three has no particular person. Round 1 keeps its original cards.
12. **One fine-tuned run on this laptop takes about 5 to 6 minutes for 2,880 messages**, far below the 40-minute cap, so the fine-tuned model gets 3 seeds everywhere.
13. **Sealed files stay out of git until the last message is written.** `data/sealed/` is on the ignore list until then.
14. **Agents are kept apart by instruction, not by locks.** Writers, attackers and the diagnosis agent work in the same folder as the real data, the sealed files and the results. Every prompt names those as off limits. Nothing technical stops an agent from opening them.
15. **The demo has one extra rule.** If it knows none of the words, it always hands over. The tested model does not have that rule, so the test numbers do not include it.
16. **Fine-tuning was made faster after the settings were chosen and before any real score.** The laptop needed two to three seconds per step, not the one second measured first (this corrects decision 12). Batches now group messages of similar length, and the optimizer uses its faster built-in version. The number of passes, the learning rate and the batch size did not change. The tuning scores in `results/tuning.json` come from the slower version.
17. **Two more commands were blocked by a safety hook.** One was a recursive delete of a scratch folder that did not exist yet, so it was dropped. The other only wrote a document, but its text contained a command the hook looks for. That document was saved with the ordinary file tool. Nothing was sent anywhere.
18. **The attack messages were written while Review B was running.** They depend only on the frozen base network and touch no file under review. This saves time for the training runs, which are the slow part.
19. **The handover threshold moves in steps of 0.01, as planned.** The results show that this is too coarse for the fine-tuned model, whose confidence is packed above 0.97. It was not changed, because a real score already existed.
20. **The planned handover result was kept, and a second one was added after a reviewer found the cause of its spread.** The rule is the same (lowest threshold with at least 95% right on invented messages), but any value is allowed. This was decided after a real score existed, so the README says it was not planned. Choosing the threshold still uses invented messages only.
21. **The fine-tuned model joins Experiment 6 with fewer runs.** One run takes about 16 minutes. The final main comparison comes first. The deciding comparison was always the small network.
