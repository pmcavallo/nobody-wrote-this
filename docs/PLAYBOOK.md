# Before you trust a model trained on synthetic data

One page. Every step comes from something this project measured. The task was sorting short travel and dinner messages into 12 topics, so check that a step fits your case before you copy it.

**1. Get a small real test set first, and seal it.**
A test made of invented messages can point you to the wrong model. Our best model, trained on real messages, scored 98.2% on real requests and only 69.7% on invented ones. For models trained on invented messages the two tests happened to agree better (97.0% and 97.3% for the fine-tuned one). You cannot know which case you are in without real messages. 600 were enough to see a gap of about 3 points.

**2. Start from a model that already knows the language.**
On the same invented messages, the fine-tuned model scored 97.5% and the small network 92.3%. That step was worth about as much as four times the data was to the small network.

**3. Try the cheap way of making data before the expensive one.**
Messages from a careful script did about as well as messages written one by one: 96.8% against 97.5% for the fine-tuned model, no clear difference. Run the cheap version as your baseline.

**4. Do not order data by the ton.**
Start with about 60 messages per topic and measure. With 720 messages in all, the fine-tuned model already scored 94.1%. Four times as many added 3.4 points. Expect to need more invented messages than real ones: with 1,200 of each, the fine-tuned model was 2.9 points behind. Buy the next batch only if the last one still helped.

**5. Do not round the "let me get a person" threshold, and set it for each trained copy.**
These models are very sure of themselves, so the third decimal matters. In steps of 0.01, as we had planned, three runs that differ only in their random start answered 20.0%, 29.7% and 84.2% of real requests alone. With any value allowed, a rule we added afterward, they answered 84.3% to 86.8%, and 94.7% of all answers were right against a goal of 95%. Close is not the same as met, so check it on real messages too.

**6. Test with messages about something else.**
A model that always answers is wrong on every off-topic message. With the threshold, the fine-tuned model still answered 4.8% of them.

**7. Use the model to find bad labels.**
Rank messages by how much they surprise a model that did not train on them. Reading the top 8% found 91.3% of the labels we had changed at random, and 69.6% when the wrong label was a believable one. Most of the other messages near the top were hard, not wrong, so a person still decides.

**8. Compare every invented message with your test set.**
We found 4 near copies among 2,880, and 14 among the 2,880 script-made ones. Short requests come out the same no matter who writes them. Remove them before training.

**9. Write down your predictions, then let someone else attack the work.**
We expected a script to lose by 10 points. It did not. A fresh reviewer showed that our most striking finding, the scattered handover rates, came from our own rounding.

**Stop and rethink if** the score on real messages is far below the score on invented ones, if repeated training runs disagree about when to hand over, or if you have no real messages to test on at all.
