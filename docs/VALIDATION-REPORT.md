# Validation report

Drafted from the independent reviews and the results files. Personal project, synthetic training data. This report makes no claim that the model meets any law, regulation or standard.

## What the model is for

It reads one short English message to a made-up travel and dinner assistant and picks one of 12 topics, or hands over to a person. It was built to answer a question about training data. It was not built for a live service.

## What was tested

| Question | How | Result |
|---|---|---|
| Does it work on messages people wrote? | 600 crowd-worker messages, 50 per topic, never shown to a writer | Small network 95.1% (range 93.5% to 96.6%). Fine-tuned 97.7% (96.6% to 98.7%) |
| How close is it to training on real data? | The same models trained on 1,200 real messages | Small +0.2 points (-1.7 to +2.1), fine-tuned -0.5 (-1.6 to +0.6). No clear difference, but with 6 to 7 times as many messages. For the small network this depends on one-letter words, see below |
| And at equal size? | 1,200 of each | Small -4.7 (-6.6 to -2.8). Fine-tuned -2.9 (-4.3 to -1.6) |
| How many messages does it take? | 120, 720, 2,880 and all | Small 60.0%, 87.4%, 92.3%, 95.1%. Fine-tuned 83.9%, 94.1%, 97.5%, 97.7% |
| Is the score luck? | 5 and 3 training runs, plus resampling of the test messages | At full size, runs differ by 1 point or less |
| Does the way of writing matter? | 2,880 messages from a script, 2,880 written one by one | No clear difference on real messages: 90.7% against 92.3% (small), 96.8% against 97.5% (fine-tuned). On later messages from the same AI writers, 64.2% against 88.3%. That test was not planned and favors the written side |
| Does it stay silent when it should? | 1,100 real off-topic messages, setting chosen on invented messages only | Planned rule: small network answers 20.3% of them, fine-tuned 23.3%. Finer rule: 5.9% and 5.1% |
| Does it survive messages written to fool it? | 240 sealed attack messages, small network, 4,316 training messages | 55.2%, and 62.0% after repair. With all 8,635 plain messages 68.1%, and 73.1% with repair added |
| Are the labels right? | 4% changed on purpose, plus agents reading samples | 91.3% of the changed ones are in the top 8% of the ranking, 69.6% if the mistakes are believable ones |
| Do you need your own model? | Fresh Claude agents labeled the 600 real messages with no training | 99.5% (98.8% to 100%), better than all our models. But the test set is public, so Claude may have seen the answers, and a large model has to be called for every message |

Charts: [size](figures/size_curve.png), [handover](figures/handover.png), [attack and repair](figures/attack_and_repair.png), [wrong labels](figures/wrong_labels.png).

**How our predictions did.** Two missed. We expected about 84% for the small network at full size and a clear gap to real data. It got 95.1% and no clear gap. We also expected written messages to beat the script by 10 points on real messages. They did not, clearly.

## What holds

- Invented messages were good enough to train a useful topic sorter for this task.
- When a model does answer a real travel message, it is right 99% of the time or more, with either handover rule.
- For models trained on the invented messages, an invented test was about right on accuracy: 92.6% against 94.7% on real ones (small), 98.6% against 97.7% (fine-tuned), no clear difference. For models trained on other data it was badly wrong, see below.
- Repair messages helped against new attacks. They made no clear difference on real messages: -0.4 points (-1.8 to +0.9).

## What does not hold

- **The planned handover rule failed, on invented messages too.** The goal was 95% right answers with half the traffic off topic. The rule moved in steps of 0.01, and both models pack their confidence into the last step. At full size it gave 84.3% (small) and 82.5% (fine-tuned) on invented messages, and 79.9% and 79.7% on real ones. In an earlier version with 2,876 messages it reached the goal for the fine-tuned model (97.8% on real messages), but its three runs answered 20%, 30% and 84% of real requests alone.
- **The finer rule was not reliable for the small network.** It was added after real scores were known. It is set to give 95% on invented messages. On real ones it gave 97.3% (range 95.9% to 98.5%) in an earlier version with 2,876 messages, a pass, and 91.8% (90.0% to 93.4%) at full size, a miss. The share answered alone went from 46.7% to 65.5%. The training set and the messages used to choose the setting had both changed.
- **The rule has no safety margin.** Chosen on half of the invented messages and tested on the other half, it missed the goal in about half of the tries. The ranges here keep the setting fixed, so they are too narrow.
- **For the fine-tuned model the finer rule is too close to call.** It gave 94.7% in the earlier version and 94.5% (93.3% to 95.5%) at full size.
- **Results for models trained on real messages rest on few answers.** They came out above the goal on real messages, but the finer setting was picked from as few as 26 answers.
- **Message for message, real data was better.** Our planned rule calls this clear for the fine-tuned model. For the small network it says "no clear difference", because the draw of invented messages moved the score by 4.8 points. Still, all five runs on real messages beat all five on invented ones.
- **Without one-letter words, "no clear difference" from real data does not hold for the small network.** This check was added on Dec 23, after the real scores were known, because a separate check with its own code pointed to it. The model and its settings did not change. With words of two or more letters only, the network got 92.0% (range 90.0% to 94.0%) after all invented messages and 95.2% (93.6% to 96.8%) after 1,200 real ones. The gap is -3.2 points (-5.4 to -0.9), and it is clear. Leaving those words out cost the invented side 3.1 points (1.7 to 4.5) and made no clear difference on the real side (+0.3, -0.5 to +1.1). So part of what the network learned from invented messages sits in words such as "I" and "a", and in pieces such as the "t" in "don't". We did not test why, and we did not test the fine-tuned model this way. Numbers: `results/exp1b_one_letter_words.json`.
- **Attacks still work.** The best version of the small network still got 27% of the sealed attack messages wrong. Other kinds of attack were not tested.
- **The invented messages are not a picture of the real ones.** A small network trained on real messages got 55.5% right on invented ones, and 63.5% on the easy ones. The fine-tuned model trained on real messages got 69.3% on invented ones and 98.2% on real ones. So an invented test cannot compare sources of training data.
- **We cannot rule out that the writer had seen the public test set.** Copies were removed. Influence cannot be measured from here.
- **Others cannot repeat the training on invented messages.** The invented messages are not published, because we cannot control how they would be used. Anyone can check the six scores in the README's main table from the saved predictions, with `scripts/check_scores.py`. Nobody else can retrain the models that learned from the messages, or check the scores on invented messages. The scores without one-letter words and the handover scores of the earlier version have no saved predictions here, so they have to be taken on trust.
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

Independent reviewers, each a fresh agent, read the messages, the code and the git history in the private version, and recomputed results. Their reports are in [docs/reviews](reviews/REVIEW-LOG.md), word for word, with what was done about each finding. They run on the same large language model as the writers, so they can share its blind spots. No person outside the project has reviewed it yet.
