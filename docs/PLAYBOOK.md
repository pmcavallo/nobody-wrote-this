# Before you trust a model trained on synthetic data

One page. Every step comes from something this project measured. The task was sorting short travel and dinner messages into 12 topics, so check that a step fits your case before you copy it. "Real" messages here were written by paid crowd workers. They come from a public dataset, so the AI that invented our data may have seen them in training. Our invented messages are not published, so others can check our main scores but cannot repeat the training on those messages.

**1. Get a small real test set first, and seal it.**
A test made of invented messages favors models trained by the same writers. On ours, a small network trained on real messages got 55.5%. On real messages it got 94.9%, one of our best results for that network. For models trained on our own invented messages, the invented test landed within about 2 points of the real one, but we only know that because we had real messages. 600 were enough to see a gap of about 3 points.

**2. Start from a model that already knows the language.**
With 720 invented messages the fine-tuned model did about as well as the small network with 8,635 (94.1% against 95.1%, no clear difference, though every run of the small network was a little higher).

**3. Try the cheap way of making data first.**
On real requests, a script did about as well as messages written one by one (96.8% against 97.5% for the fine-tuned model, no clear difference). On more messages from our own AI writers, the small network trained on the script scored 64.2% against 88.3%. That test favors our writers: training on 1,200 real messages gave only 55.5% there. So variety may matter, but test it on messages from your own users before you pay for it.

**4. Expect to need more invented messages than real ones, and stop when they stop helping.**
With 1,200 of each, invented data was 2.9 points behind real data for the fine-tuned model. 2,876 invented messages closed that gap as far as we can tell. Almost tripling the number after that added nothing clear. Then check that the result does not hang on a small choice: without one-letter words such as "I", our small network fell 3.1 points and was clearly behind real data again.

**5. Check the "let me get a person" setting on messages that did not choose it, and on real ones, every time you retrain.**
We set the rule to be right 95% of the time on a set of invented messages. (This finer rule was added after real scores were known.) On other invented messages it missed that goal about half the time. On real messages the small network got 97.3% in one version and 91.8% in the next. The fine-tuned model got 94.7% and 94.5%. So aim above your goal, to leave room. And do not move the setting in steps of 0.01: these models are often more than 99.9% sure, and three near-identical runs answered 20%, 30% and 84% of real requests alone with our first, coarse rule.

**6. Test with messages about something else.**
Most handover mistakes came from there. A model that always answers was right on fewer than half of all messages when half were off topic. With the finer setting, our models trained on all the invented messages still answered 5% to 6% of the off-topic ones.

**7. Use the model to find bad labels.**
Rank messages by how much they surprise a model that did not train on them. Reading the top 8% found 91.3% of the labels we had changed at random, and 69.6% when the wrong label was a believable one. Most other messages near the top were hard, not wrong, so a person still decides.

**8. Attack the model, then keep a second set of attacks sealed.**
Repair messages aimed at known weak spots beat the same number of plain ones on new attacks (62.0% against 55.2% for the small network). Twice as much plain data helped as well (68.1%), and repair still added to it (73.1%). Repairs made no clear difference for real people. The new attacks were of the same kind as the first ones, so expect less against a different kind.

**9. Compare every invented message with your test set.**
We found 5 near copies among 8,640, and 14 among the 2,880 script-made ones. Remove them before training.

**10. Write down your predictions, then let someone else attack the work.**
We expected a script to lose by 10 points on real messages. It did not. A fresh reviewer also showed that our most striking early finding came from our own rounding.

**Stop and rethink if** the handover setting has never been checked on real messages, if repeated training runs disagree about when to hand over, or if you have no real messages to test on at all.
