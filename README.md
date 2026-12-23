# Nobody wrote this

**Can you trust a model that learned only from data nobody wrote?**

For this task, mostly yes: a model that already knew English, trained only on messages invented by AI, did about as well on real messages as the same model trained on real ones. The small network's result is less certain, because it depends on counting one-letter words. Both needed more invented messages than real ones, and the rule for handing over to a person could not be trusted without a check on real messages.

| Trained on | Small network | Model that already knew English |
|---|---|---|
| All invented messages (8,635 and 7,771) | **95.1%** right | **97.7%** right |
| 1,200 invented messages | 90.2% | 95.3% |
| 1,200 real messages | 94.9% | 98.2% |

*All invented data here is synthetic, written by Claude, a large language model. "Real" means written by paid crowd workers, not by live customers. Every score is on 600 real messages.*

![Main comparison](docs/figures/main_comparison.png)

**Try it:** [the demo](docs/index.html) is one file: download it and double-click. Then read the [one-page playbook](docs/PLAYBOOK.md).

## Four findings

1. **Invented data caught up with real data, but it took more of it.** With 1,200 messages each, the invented side was 4.7 points behind for the small network and 2.9 for the other model.
2. **The rule for handing over to a person was not reliable on real messages.** Our planned rule was too coarse. A finer one, added after we knew real scores, was set to be right 95% of the time on invented messages. On real ones the small network got 97.3% in one version and 91.8% in the next.
3. **A cheap script did about as well on real requests.** Messages filled in from sentence patterns worked about as well as messages written one by one.
4. **Attack and repair helped against new attacks, but not with real people.** Trained on messages aimed at its weak spots, the small network got 62.0% of new attacks right, against 55.2% without them. On real messages: no clear difference.

## How it worked

1. AI agents invented requests to a travel company that does not exist, one by one, on 12 topics such as booking a flight.
2. Two models learned from them: a small network that counts words, and DistilBERT, which had already read a lot of English.
3. We wrote down our predictions. Then the 600 real messages, sealed until then, decided.
4. Other agents attacked the small network, named its weak spots and wrote new training messages to repair them.
5. Fresh agents reviewed the work and tried to prove it wrong. Every finding is in the [review log](docs/reviews/REVIEW-LOG.md).

For more, read the [validation report](docs/VALIDATION-REPORT.md) and [the plan with our predictions](docs/PLAN.md).

## Run it

Needs Python 3.12. These steps take a few minutes and use only the small network.

```
git clone https://github.com/pmcavallo/nobody-wrote-this
cd nobody-wrote-this
pip install -r requirements.txt
python scripts/get_real_data.py
python scripts/leak_check.py
python -m pytest -q
python scripts/run_experiments.py exp1 exp7
python scripts/make_figures.py
```

`exp1` reuses the saved predictions in `data/sealed/preds/`. Move it away to train again. The [notebook](notebooks/Nobody_Wrote_This.ipynb) explains each step in plain words.

## Limits

- **One easy task.** Twelve clear topics, short messages, English only.
- **The AI may have seen the test.** The real messages have been public since 2019. We removed near copies but cannot rule out influence.
- **Crowd workers are not customers.** Nothing was tested on live traffic.
- **The small network's score depends on a detail.** When it ignores one-letter words such as "I" and "a", it gets 92.0% after invented messages and 95.2% after real ones. That gap is clear. We checked this after real scores were known.
- **The same AI wrote, built and reviewed this.** It shares its own blind spots. No outside person has reviewed the project.

## Credits

Real messages: CLINC150, from Larson et al. (2019), *An Evaluation Dataset for Intent Classification and Out-of-Scope Prediction*, CC BY 3.0. A script downloads them.

Personal project. Paulo Cavallo, PhD set the question, the rules and the approvals. Claude (Anthropic) wrote the messages, the code and the documents. The MIT license covers only the code, not [the messages](data/README.md).
