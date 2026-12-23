# Validation report

Drafted from the independent reviews and the results files. Personal project, synthetic training data. This report makes no claim that the model meets any law, regulation or standard.

## What the model is for

It reads one short English message to a made-up travel and dinner assistant and picks one of 12 topics, or hands over to a person. It was built to answer a question about training data. It was not built for a live service.

## What was tested

| Question | How | Result |
|---|---|---|
| Does it work on messages people wrote? | 600 crowd-worker messages, 50 per topic, never shown to a writer | Small network 95.1% (range 93.5% to 96.6%). Fine-tuned 97.7% (96.6% to 98.7%) |
| How close is it to training on real data? | The same models trained on 1,200 real messages | Small +0.2 points (-1.7 to +2.1), fine-tuned -0.5 (-1.6 to +0.6). No clear difference, but with 6 to 7 times as many messages |
| And at equal size? | 1,200 of each | Small -4.7 (-6.6 to -2.8). Fine-tuned -2.9 (-4.3 to -1.6) |
| Is the score luck? | 5 and 3 training runs, plus resampling of the test messages | At full size, runs differ by 1 point or less |
| Does the way of writing matter? | Messages from a script, same number | No clear difference on real messages. Far worse on trickier wording: 64.2% against 88.3% |
| Does it stay silent when it should? | 1,100 real off-topic messages, setting chosen on invented messages only | Planned rule: small network answers 20.3% of them, fine-tuned 23.3%. Finer rule: 5.9% and 5.1% |
| Does it survive messages written to fool it? | 240 sealed attack messages, small network, 4,316 training messages | 55.2%, and 62.0% after repair |
| Are the labels right? | 4% changed on purpose, plus agents reading samples | 91.3% of the changed ones are in the top 8% of the ranking, 69.6% if the mistakes are believable ones |

## What holds

- Invented messages were good enough to train a useful topic sorter for this task.
- When a model does answer a real travel message, it is right 99% of the time or more, with either handover rule.
- Repair messages helped against new attacks. They made no clear difference on real messages: -0.4 points (-1.8 to +0.9).

## What does not hold

- **The planned handover rule failed, on invented messages too.** The goal was 95% right answers with half the traffic off topic. The rule moved in steps of 0.01, and both models pack their confidence into the last step. It gave 84.3% (small) and 82.5% (fine-tuned) on invented messages, and 79.9% and 79.7% on real ones.
- **The finer rule looked better on invented messages than on real ones.** It was added after real scores were known. It passed on invented messages (95.1% for both). On real ones it gave 91.8% (range 90.0% to 93.4%) for the small network, under the goal. The fine-tuned model got 94.5% (93.3% to 95.5%), too close to call. Models trained on real messages met the goal with settings chosen on the same invented messages.
- **The setting does not carry over to a retrained model.** In an earlier version with a third of the data, the small network at its finer setting answered 46.7% of real requests alone. At full size it answered 65.5%. The messages used to choose the setting had changed too.
- **Message for message, real data was better.** Our planned rule calls this clear for the fine-tuned model. For the small network it says "no clear difference", because the draw of invented messages moved the score by 4.8 points. Still, all five runs on real messages beat all five on invented ones.
- **Attacks still work.** After repair, the small network got 38% of the sealed attack messages wrong. Other kinds of attack were not tested.
- **The invented messages are not a picture of the real ones.** A small network trained on real messages got 55.5% right on invented ones, and 63.5% on the easy ones.
- **We cannot rule out that the writer had seen the public test set.** Copies were removed. Influence cannot be measured from here.
- **"Real" is narrow.** The test messages are requests from paid crowd workers. Live traffic was not tested.
- **Some topics are weaker.** At full size the small network got 87.6% of new table bookings and 88.0% of travel ideas right, against 100% of travel warnings and restaurant reviews.

## When to use it, and when not to

Reasonable uses: teaching, a first version of a topic sorter while real messages are being collected, and checking labels.

Do not use it to answer customers without a person behind it, in another language, for topics outside the 12, or where a wrong answer costs someone money, safety or a missed flight. A travel warning question belongs with an official source.

## What should make you stop using it

- Accuracy on a fresh sample of 200 or more real messages falls under 85%, the level this project fixed in advance as strong.
- The share of off-topic messages it answers rises clearly above what is reported here.
- A retrained copy hands over at a very different rate from the one before it.
- People start writing about things the 12 topics do not cover.

## How this was checked

Independent reviewers, each a fresh agent, read the messages, the code and the git history, and recomputed results. Their reports are in [docs/reviews](reviews/REVIEW-LOG.md), word for word, with what was done about each finding. They run on the same large language model as the writers, so they can share its blind spots. No person outside the project has reviewed it yet.
