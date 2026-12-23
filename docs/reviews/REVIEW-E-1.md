Review of `_scratch/public-clone/` at `5669cd2` (62 commits, 186 files, 403 file versions).

**No High findings. No trainable data is left in the clone, and every README step works.**

## Findings

**1. Medium. "Nobody else can retrain the models" is not true for the models trained on real data.**
- Where:
  - README: "So nobody else can retrain the models" and "You can check the scores, not repeat the training".
  - Validation report, "Others cannot repeat the training": "Nobody else can retrain the models".
  - Playbook intro, and the data card's opening section, say the same.
- Evidence: the README's third table row is trained on 1,200 public CLINC150 messages. The docstring in `scripts/assemble.py` says "Every set except real1200 needs the messages". I retrained the seed 0 small network in seconds, using the repo's own `SmallNet`, `results/settings.json` and downloaded data. It scored 94.5%, with the same 600 answers as the saved run.
- What blocks a visitor: `run_experiments.py` stops for every experiment, so there is no ready command for this.
- Fix: write "nobody else can retrain the models that learned from invented messages". Optionally add a small command for the real-data reference.

**2. Medium. "You can check the scores" promises more than a visitor can check.**
- Where: README heading "Check our scores" and the Limits line; playbook intro ("the scores can be checked"); data card ("Others can check the scores").
- Evidence: `check_scores.py` checks only the six numbers in the main table. These README numbers have no saved predictions behind them:
  - The one-letter-word scores, 92.0% and 95.2%. These carry the main caveat.
  - The earlier-version handover score, 97.3%.
- The full-size handover score (91.8%) and the attack scores (62.0% and 55.2%) can be recomputed from `sealed/preds`, but no script does it. For the attack scores the labels must be inferred from row order, because the attack set is not published.
- The validation report has the right wording: "the main scores".
- Fix: say "the six scores in the table" or "the main scores" everywhere. Name the one-letter check as something visitors must take on trust.

**3. Medium. The batch cards are described as removed, but one command recreates them.**
- Where: `docs/DECISIONS.md` item 33 says the batch cards were taken out of every commit. `.gitignore` lists `data/cards/` under "everything that could recreate them or is useless without them".
- Evidence: `python scripts/make_batch_cards.py` has no guard. It wrote 144 cards (rounds 2 to 12 and the off-topic set) from its fixed seed. `repair_cards` is there too.
- Effect: the cards hold no message text, so nothing trainable leaks. With the published writer briefs, though, they are the full recipe for asking a model for similar data. The original messages do not come back.
- Fix: either accept this and say in item 33 that the script can remake the cards, or remove or guard the script and clean the history.

**4. Low. The published model contains material from the messages, and no text says so.**
- Where: `models/*.npz` and `docs/index.html`.
- Evidence: the handover model stores 6,000 vocabulary entries, 3,727 of them word pairs, including misspellings such as "resevation". The base model has the same format.
- I do not consider this recoverable text. For five published examples, only 1 of 6, 5 of 12, 9 of 14, 1 of 4 and 5 of 7 word pairs were in the list. Anyone can still use the network itself to label other text.
- Fix: one sentence in `data/README.md`: "The published small networks contain a list of common words and word pairs from the messages, but no message."

**5. Low. What is missing is not listed in one place.**
- `data/README.md` covers the messages, but not the template script, cards, changed-label list or left-out ids. Those are only in decision 33, and the data card mentions the script.
- `docs/PLAN.md` still says the second attack set "lives in `data/sealed/`". A visitor will find that folder without it.
- Fix: add one line to `data/README.md`, and "(private version)" to the plan sentence.

**6. Low. Finding 3 in the README is short on context.**
- "A cheap script did about as well on real requests" is supported: 90.7% against 92.3%, and 96.8% against 97.5%, no clear difference.
- It leaves out that the script scored 64.2% against 88.3% on later AI-written messages. The validation report and playbook both give that, with the bias explained.
- Fix: add "but far worse on other AI-written messages, a test that favors our writers", if the word limit allows.

**7. Low. Small polish.**
- `docs/figures/demo_answers.png` is not linked from any document.
- `check_round.py` and `large_model.py` without an argument give a Python `IndexError`. With the documented arguments they stop cleanly.
- Commit `7f0588b` ("Take the name of an email provider out of a review") is now empty. It is harmless but draws attention.
- `LICENSE` is plain MIT and does not state the code-only limit. The review log says this was a deliberate choice.

## What I checked, by question

**1. Data left.**
- I extracted every stored object: 403 blobs, 244 trees, 62 commits. None is outside a commit.
- There are no message files, template script, cards, flip key or attack texts in any version.
- Only the current notebook has saved output; the nine older versions have none. It shows 12 messages.
- `WEAKNESSES.md` quotes 17 messages. `exp7_wrong_labels.json` quotes 3 in both versions. The reviews quote roughly 10, mostly fragments. `data/README.md` repeats three from the notebook. My rough total is under 60.
- The `.npz` prediction files hold probabilities, a row count, a timing and a hash.
- No CLINC150 message of five or more words appears word for word in any text file version (counts only).

**2. Honesty.**
- The README, data card, `data/README.md`, validation report, playbook, agents page, notebook and script comments all say the messages are not published. Apart from the points above, I found no current sentence saying they are here.
- The review log explains that reviewers saw a private version, and that the three old commit ids in REVIEW-B-2 no longer exist.

**3. Steps.**
- A fresh local clone with torch, pandas, matplotlib, transformers and jupyter blocked downloaded the data and ran `check_scores.py`. It ended with "The same as in results/". So numpy and scikit-learn are enough.
- Tests: 31 passed, 2 skipped (the private rules file and the messages). The demo test ran in Node.
- All internal links resolve.
- With their documented arguments, the scripts that need messages print "This step needs the messages, which are not published."
- `try_network.py` works.

**4. Numbers.** My own code matched these:

| Check | Result |
|---|---|
| Main table, small network | 95.1 / 90.2 / 94.9 |
| Main table, fine-tuned | 97.7 / 95.3 / 98.2 |
| Gaps at 1,200 each | -4.7 and -2.9 |
| Gaps at full size | +0.2 and -0.5, both ranges include zero |
| Handover on real messages, full size | 91.8% and 94.5% |
| Sealed attack | 55.2 / 62.0 / 68.1 / 73.1 |
| Large model | 99.5% |

The 97.3% and the one-letter figures match `results/`, but I could not recompute them. The README is 698 words by `wc`.

**5. Public safety.**
- My search of all text file versions for the listed private names, university and machine terms, local paths, emails and keys found only harmless hits. The one address is Anthropic's no-reply address, also in the commit messages. The author address is a GitHub no-reply one.
- The repo's own tracked and history scans report 0 problems, using general patterns only because the private word list is not in the clone.

## Not checked
- The github.com clone address and external links.
- Any Python version other than the installed one.
- The demo by eye in a browser. I viewed both screenshots and relied on the Node test.
- Fine-tuned retraining.

**Side effects.** Running the scripts left git-ignored files in the clone: `data/cards/` (144 files) and caches. `data/real/` is also there, and I believe it was present before I ran anything. Tracked files are unchanged. Delete `data/cards/` or re-clone before using that folder. My scripts and a second clone are in `_review_scratch/`.

Ready after fixes.
