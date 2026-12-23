# Before you trust a model trained on synthetic data

One page. Every step comes from something this project measured. The task was sorting short travel and dinner messages into 12 topics, so check that a step fits your case before you copy it. "Real" messages here were written by paid crowd workers. They come from a public dataset, so the AI that invented our data may have seen them in training.

**1. Get a small real test set first, and seal it.**
You cannot know how good invented data is without one. A test made of invented messages gives the wrong picture: a small network trained on real messages got only 55.5% right on our invented ones, and 94.9% on real ones. 600 real messages were enough to see a gap of about 3 points.

**2. Start from a model that already knows the language.**
With 720 invented messages the fine-tuned model did about as well as the small network with 8,635 (94.1% against 95.1%, no clear difference, though every run of the small network was a little higher).

**3. Try the cheap way of making data first, then test it on hard wording.**
On short, clean real requests, a script did about as well as messages written one by one (96.8% against 97.5% for the fine-tuned model, no clear difference). On trickier invented messages the small network trained on the script fell to 64.2%, against 88.3%. If your users write in unusual ways, pay for variety.

**4. Expect to need more invented messages than real ones, and stop when they stop helping.**
With 1,200 of each, invented data was 2.9 points behind real data for the fine-tuned model. 2,876 invented messages closed that gap as far as we can tell. Tripling the number after that added nothing clear.

**5. Check the "let me get a person" setting on real messages.**
We trained on invented messages and chose the setting on invented messages too. It passed our goal of 95% right answers there. On real messages it gave 91.8% and 94.5%. (This finer rule was added after real scores were known.) Two more lessons: do not move the setting in steps of 0.01, because these models are often more than 99.9% sure, and our coarse rule gave only about 80%. And choose it again after every retraining.

**6. Test with messages about something else.**
Most handover mistakes came from there. A model that always answers was right on fewer than half of all messages when half were off topic. With the finer setting, our models still answered 5% to 6% of the off-topic ones.

**7. Use the model to find bad labels.**
Rank messages by how much they surprise a model that did not train on them. Reading the top 8% found 91.3% of the labels we had changed at random, and 69.6% when the wrong label was a believable one. Most other messages near the top were hard, not wrong, so a person still decides.

**8. Attack the model, then keep a second set of attacks sealed.**
Repair messages aimed at known weak spots beat the same number of plain ones on new attacks (62.0% against 55.2%). They made no clear difference for real people. The new attacks were of the same kind as the first ones, so expect less against a different kind.

**9. Compare every invented message with your test set.**
We found 5 near copies among 8,640, and 14 among the 2,880 script-made ones. Remove them before training.

**10. Write down your predictions, then let someone else attack the work.**
We expected a script to lose by 10 points on real messages. It did not. A fresh reviewer also showed that our most striking early finding came from our own rounding.

**Stop and rethink if** the handover setting has never been checked on real messages, if repeated training runs disagree about when to hand over, or if you have no real messages to test on at all.
