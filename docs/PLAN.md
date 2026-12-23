# Plan

Written and committed before any model trained on invented messages was scored on real ones. Git history shows the order. A planning check on Dec 22 had already scored a similar network trained on **real** messages (about 94%, and about 71% with 10 real messages per intent) and had looked at its handover on real data. So the reference figure below is a known result, not a prediction.

Changed after the first independent review and still before the first such score: see `docs/reviews/REVIEW-LOG.md`.

## Question

Can you trust a model that learned only from data nobody wrote?

## Data

- **Training:** invented messages, written one by one by AI agents. Synthetic. 12 intents, balanced.
- **Real test:** 600 messages from CLINC150 (validation plus test parts), 50 per intent. "Real" here means written by paid crowd workers as requests to an assistant. They are human-written, but they are not live customer traffic.
- **Real reference:** 1,200 CLINC150 training messages, 100 per intent.
- **Real off-topic:** 1,100 CLINC150 out-of-scope messages.
- Invented messages that are an exact or near copy of any real one (word overlap of 0.8 or more) are removed from training. Only the counts are printed. The same goes for training messages that nearly copy a sealed attack message.
- 18 of the 600 real test messages nearly copy a real training message. They stay in the main score, and Experiments 1 and 2 also show the scores without them.
- Real messages stay sealed. Until all writing is finished, scripts print overall real scores only.

## Models

| | Small network | Fine-tuned model |
|---|---|---|
| Input | word and word-pair counts (TF-IDF), at most 6,000 | the text itself |
| Body | one hidden layer of 64 | distilbert-base-uncased |
| Seeds | 0, 1, 2, 3, 4 | 0, 1, 2 |
| Update steps | at least 1,000 | at least 200 |

Learning rate, passes over the data and dropout are chosen by `run_experiments.py tune` on **invented** messages only: train on 90% of the base, score on the held-out 10%, take the best accuracy and break ties by loss. That 10% is never used to choose the handover threshold. Tuning runs once, on rounds 1 to 4, before the first real score. The chosen values go to `results/settings.json` and then stay frozen for every experiment, training sets of every size and the real reference included. This may slightly favor the invented data, because nothing is tuned for the real reference.

## How scores are made

- **Accuracy** is the mean over seeds. The lowest and highest seed are shown.
- **95% range:** resample the test messages 10,000 times. It covers luck in the test messages. It does not cover luck in training (the seeds show that) or luck in which messages the writers happened to write.
- **Comparing two models:** paired bootstrap on the same test messages. A difference is called clear only if its range leaves out zero and it is larger than the gap between the best and worst seed of either model. Otherwise the wording is "no clear difference".
- **Reading the main number:** 85% or more is strong, 75% to 85% is useful, under 75% is weak. Always shown next to the real reference.

## Experiments and predictions

| # | Question | Comparison | Prediction |
|---|---|---|---|
| 1 | Does learning from invented messages work on real ones? | small network, all plain rounds against the 1,200 real | About 80% on 2,880 invented and 84% on all, against about 94% for the reference (known from planning). The gap stays clear |
| 2 | Does a model that already knows English close the gap? | fine-tuned against small, same data | Yes, most of it. About 92% on invented, 97% on real |
| 3 | How many messages do you need? | 120, 720, 2,880, all | Small network about 50%, 70%, 80%, 84%. Gains shrink each step. The fine-tuned model is above 85% by 720 |
| 4 | Do messages written one by one beat a script? | 2,880 against 2,880 | Yes, by about 10 points for the small network and less for the fine-tuned model |
| 5 | Does it know when to hand over? | threshold chosen on invented, tested once on real | The small network cannot reach 95% on invented data without staying silent often. On real messages it is right less often than the threshold promised |
| 6 | Can agents find and repair weak spots without real data? | base + 1,440 repair against base + 1,440 plain | Repair helps on the sealed attack set. No clear difference on real messages |
| 7 | Can the network find wrong labels? | 4% flipped, ranked by loss | About 60% of the flips in the top 4% of the list, 80% in the top 8% |
| 8 | Do you need your own model at all? | a large model labels the 600 without training | Large model about 97%, close to the fine-tuned model on real data |

### Scoring rules fixed now

- **Experiment 1.** The main comparison mixes two causes, the source of the messages and how many there are. So it also shows the small network on 1,200 invented messages, 100 per intent, drawn again for each seed.
- **Experiment 3.** The 120 messages are 10 per intent from round 1, drawn again for each seed. The sets are nested: 720 is round 1, 2,880 is rounds 1 to 4.
- **Experiment 4.** `scripts/make_templates.py` was written in good faith and committed with this plan. (Added on Dec 23: that script and the messages are not published.) The same removal of near copies applies to both sides. A script with 144 sentence patterns does not give 2,880 independent messages, and the templates have no hard or edge messages. That is the shortcut as people use it, not a flaw to correct.
- **Experiment 5.** Models train on 90% of the plain rounds. The held-out 10% plus the same number of invented off-topic messages choose the threshold. Steps of 0.01. The lowest threshold where at least 95% of answers are right, with every off-topic answer counted as wrong. If none reaches 95%, take the best one that still answers at least 10% of travel messages, and say so. Each seed gets its own threshold. On real data the same measure gives travel and off-topic equal weight. The reference trained on real messages goes through the same steps with the same invented messages.
- **Experiment 6.** The two deciding comparisons are the small network with repair against the small network with plain data, on the sealed attack set and on the 600 real messages. Everything else is extra. The small network decides because the attackers aim at it. The first attack set is used for the diagnosis, the second is sealed until the end: it lives in `data/sealed/` of the private version, no script shows its text, and a separate agent does its reading check. Both scores are reported.
- **Experiment 7.** The flip seed for the main number is 0. Four more draws show how much luck matters. The network used to rank a message never trained on it (5 folds).
- **After the first real score,** bugs may be fixed, but no message text or setting changes to raise it. If a fix changes a score, both numbers are reported.
- **From the first real score on, the writer brief and the cards for rounds 5 to 12 are frozen.** Only the automatic list of overused openings and places may change. Tuning refuses to run twice.
- **Experiment 6, base bar.** The attackers keep messages that fool the base network, so its attack score is low by design. No claim is made from "repair against base" alone.
- **Sizes grow during the night.** Results are first made on 2,880 plain messages and made again when more rounds are finished. The last complete run is the one reported.
