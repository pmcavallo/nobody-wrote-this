# Data card: the invented messages

**All of these messages are synthetic.** Claude, a large language model, wrote them in one night. No person typed them. The company they are written to, Totally Invented Travel, does not exist.

This is the record of one experiment, so that its results can be checked. It is not a dataset release. The code license does not cover the messages: see [data/README.md](../data/README.md).

## What is in it

| Set | Folder | Messages | Labels |
|---|---|---|---|
| Plain rounds 1 to 12 | `data/invented/round_01` to `round_12` | 8,640 | the 12 intents |
| Off-topic | `data/invented/off_topic` | 720 | `off_topic`: half close to travel and food, half far from it |
| Attack, first set | `data/invented/attack_a` | 240 | the 12 intents. Written to fool the small network. Never used for training |
| Attack, sealed set | `data/sealed/attack_b` | 240 | the same. Sealed until the end |
| Repair | `data/invented/repair` | 1,440 | the 12 intents. Aimed at the weaknesses in `docs/WEAKNESSES.md` |
| Templates | `data/templates` | 2,880 | the 12 intents. Made by a script on purpose |

Each line has `id`, `text`, `intent`, `difficulty` and `round`. The 12 intents are balanced in every set except the off-topic one, which has a single label.

Difficulty in the plain rounds: 60% easy (the intent is obvious), 30% hard (uses words from another intent, one label still clearly right), 10% edge (very short, misspelled, rambling or odd).

## How it was made

1. A script made the batch cards: intent, difficulty, a kind of person, a mood, a length and a typing habit. The cards hold no message text. The seed is fixed.
2. Fresh writer agents wrote 60 messages per batch, one by one. No template, word list or script made message text. The one exception is `data/templates/`, made by a script on purpose for Experiment 4 and labeled that way.
3. A script checked every round. A round that failed was fixed before the next one started.
4. The lead agent read 24 random messages per round and every message a writer was unsure about, and rewrote weak ones by hand. The quality files list each rewrite.

## Checks in every round (`docs/quality/`)

- The right number of messages, labels and difficulty.
- No exact copy, within the round or of an earlier round.
- At most 2% near copies inside an intent (word overlap of 0.8 or more).
- No sentence skeleton over 2% of an intent, once places, names, dates and numbers are blanked.
- No real company from a short blocklist, no email addresses, phone numbers or long numbers.
- Every invented message is compared with the real ones used in this project. Exact and near copies stay in the files but are left out of training. Their ids are in `data/excluded_ids.json`, and the counts are in `results/leak_check.json`. In all: 5 of 8,640 plain messages and 14 of 2,880 templates. None of the repair, off-topic or sealed attack messages was a copy of a real one.

## Known problems

- **One author.** Every writer is the same model. The voices differ, but reviewers noticed a house style: small stories with a twist, jokes, and more backstory than most people would type.
- **Some labels are judgment calls.** Reviewers read samples and questioned a few. We read the 20 messages the network finds hardest: none is plainly wrong, and two are loose enough to argue about (`r02-cancel_reservation-011` and `r04-carry_on-050`). Later reviewers named a few more, such as `r12-book_hotel-038`, `r05-restaurant_reviews-032` and `rep-cancel_reservation-033`.
- **Restaurant names are invented but were not checked against real businesses.** A plain name could match a real place by chance.
- **English only,** mostly US spelling, with some deliberate slips.
- **Harder or more varied than the real test messages.** A small network trained on 1,200 real messages got only 55.5% right on rounds 5 to 12 (5,759 messages): 63.5% of the easy ones, 42.8% of the hard ones and 45.4% of the odd ones. By design 40% are hard or odd, which explains part of the gap. We did not separate style from topic range.
- **Not a picture of real customers.** The mix of people, places and moods came from cards, not from any population. Do not use it to study how people travel or write.
- **The model may have seen the public test set.** CLINC150 has been public since 2019, so Claude may have read it in training. Writers were told not to imitate any dataset, and copies were removed, but a subtle influence cannot be ruled out.

## Real data used for testing only

CLINC150 (Larson et al., 2019), CC BY 3.0. Paid crowd workers wrote these messages as requests to an assistant. They are human-written, but they are not live customer traffic. They are not in this repo: `scripts/get_real_data.py` downloads them.
