# Validation report

Drafted from the independent reviews and the results files. Personal project, synthetic training data. This report makes no claim that the model meets any law, regulation or standard.

## What the model is for

It reads one short English message to a made-up travel and dinner assistant and picks one of 12 topics, or hands over to a person. It was built to answer a question about training data. It was not built for a live service.

## What was tested

| Question | How | Result |
|---|---|---|
| Does it work on messages people wrote? | 600 crowd-worker messages, 50 per topic, never shown to a writer | Small network 92.3% (range 90.3% to 94.2%). Fine-tuned 97.5% (96.3% to 98.5%) |
| How close is it to training on real data? | The same models trained on 1,200 real messages | Small network 2.6 points behind, a clear difference. Fine-tuned 0.7 points behind, no clear difference |
| Is the score luck? | 5 and 3 training runs, plus resampling of the test messages | Runs differ by about 1 point. The ranges are above |
| Does the source of the invented data matter? | Messages from a script, same number | No clear difference |
| Does it stay silent when it should? | 1,100 real off-topic messages, threshold chosen on invented messages only | Small network answers 6.6% of them, fine-tuned 1.6% |
| Are the labels right? | 4% changed on purpose, plus reviewers reading samples | 91.3% of the changed ones are in the top 8% of the ranking. Reviewers questioned a handful of our own labels, and we rewrote them |

## What holds

- Invented messages were good enough to train a useful topic sorter for this task.
- When the models do answer at the chosen setting, they are right 99.2% (small) and 99.9% (fine-tuned) of the time on real travel messages.
- A second set of code, written by a reviewer, @@RECOMPUTE@@

## What does not hold

- **The small network never met the 95% goal.** With half the traffic off topic, 90.7% of its answers were right on real messages, and 91.3% on invented ones.
- **The handover setting is not stable for the fine-tuned model.** Three runs answered 20.0%, 29.7% and 84.2% of real requests alone. The setting moves in steps of 0.01, and the model's confidence is packed into the last two steps.
- **We cannot rule out that the writer had seen the public test set.** Copies were removed. Influence cannot be measured from here.
- **"Real" is narrow.** Crowd workers wrote the test messages as clean, single requests. Live messages are longer, messier and sometimes ask two things at once. That was not tested.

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
