# Decisions

Written by the lead agent during the night, newest last. Each entry says what was decided and why.

1. **Writers handle four batches each.** Three writers per round, four intents each, rotated between rounds. A fresh writer starts every round. This keeps the limit of three at a time and still gives every round three separate voices.
2. **A shared writer brief.** `docs/briefs/writer.md` holds the writer rules, so every writer reads the same text. The hard limits are copied in full into every prompt.
3. **Writers can see the project rules file.** The tool loads it for every agent on its own. That file contains rough numbers from planning (what a network trained on real messages scores), but no real message and no score of anything trained on invented data. Writers were told not to open real data, results or other documents.
4. **The privacy scan reads its private words from two local files** that git never sees, so the words do not appear in the repo.
5. **One command was blocked.** While building the private word list for the scan, the lead agent typed the name of a private folder as a word to look for. A guard blocked the whole command. The folder was not opened or needed. The word was dropped and the scan covers the rest.
6. **One read outside the project folder.** The lead agent once printed the output file of its own background job, which the tool keeps in a temporary folder outside the project. It held only the job's own output. It was not repeated.
7. **Skeleton rule.** One use of a sentence shape is always allowed, because in a batch of 60 two uses are already 3%. From round 2 on, the share is measured over all rounds so far.
8. **Models train on full stated sizes; only the handover model holds out 10%.** Experiments 1 to 4 and 6 use every message in the set. Settings and the handover threshold need unseen invented messages, so they use models trained on the other 90%.
9. **Small training sets get extra passes.** Every model gets a minimum number of update steps, so a small set is not punished for having few batches.
10. **"All invented" means all plain rounds.** The repair set is aimed at one network's weak spots, so a model trained on everything, repair included, is reported as an extra and not as the main number. Fixed before any real score.
