# Roadmap

These are ideas, not promises. Each one comes from something this project could not settle.

1. **A private test, written by people and never put online.** The real messages used here have been public since 2019, so the AI may have seen them. A private test would remove that doubt.
2. **A handover rule with a safety margin, set and checked on real messages.** A rule set to be right 95% of the time on invented messages did not reliably reach that on real ones. The idea is to aim higher than the goal, set the rule on one group of real messages and check it on another.
3. **A harder task, with topics that overlap.** The 12 topics here are clear and easy to tell apart. Invented data may do worse when two careful people could disagree on the label.
4. **Why one-letter words matter.** When the small network ignores words such as "I" and "a", it falls clearly behind the one trained on real messages. We do not know why. We also have not tested whether the fine-tuned model has the same weakness.
5. **A sealed test that the writing agents cannot reach.** Here the agents were told not to open the real messages, but nothing technical stopped them. The test could be kept in a place they have no access to.
6. **An outside reviewer.** Every review so far was done by the same AI that wrote and built the project. A person with no part in it could catch what it misses.

The evidence behind these ideas is in the [validation report](VALIDATION-REPORT.md) and in [who did what](AGENTS.md).
