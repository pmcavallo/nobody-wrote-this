# Before you trust a model trained on synthetic data

One page. Every step comes from something this project measured. The task was sorting short travel and dinner messages into 12 topics, so check that a step fits your case before you copy it.

**1. Get a small real test set first, and seal it.**
A test made of invented messages gave the wrong picture. The small network scored 88.8% on held-out invented messages and 92.3% on real ones, because our writers made harder messages than people did. Yours may be easier than real life, which is the dangerous direction. Only real messages can tell you. 600 were enough to see a gap of about 3 points.

**2. Start from a model that already knows the language.**
On the same invented messages, the fine-tuned model scored 97.5% and the small network 92.3%. That step was worth more than any other change we tested.

**3. Try the cheap way of making data before the expensive one.**
Messages from a careful script did about as well as messages written one by one: 96.8% against 97.5% for the fine-tuned model, no clear difference. Run the cheap version as your baseline.

**4. Do not order data by the ton.**
Start with about 60 messages per topic and measure. With 720 messages in all, the fine-tuned model already scored 94.1%. Four times as many added 3.4 points. Buy the next batch only if the last one still helped.

**5. Set the "let me get a person" threshold on real messages.**
Chosen on invented messages, the setting kept mistakes rare but was unpredictable. Three identical training runs answered 20.0%, 29.7% and 84.2% of real requests alone. Check it on every trained copy, not once.

**6. Test with messages about something else.**
A model that always answers is wrong on every off-topic message. Even at its best setting, the small network still answered 6.6% of them.

**7. Use the model to find bad labels.**
Rank messages by how much they surprise a model that did not train on them. Reading the top 8% found 91.3% of the labels we had changed on purpose. Most of the other messages near the top were hard, not wrong, so a person still decides.

**8. Compare every invented message with your test set.**
We found 4 near copies among 2,880, and 14 among the 2,880 script-made ones. Short requests come out the same no matter who writes them. Remove them before training.

**9. Write down your predictions, then let someone else attack the work.**
We expected a script to lose by 10 points. It did not. Fresh reviewers found that our "sealed" test set could have been printed by our own script, before it did any harm.

**Stop and rethink if** the score on real messages is far below the score on invented ones, if repeated training runs disagree about when to hand over, or if you have no real messages to test on at all.
