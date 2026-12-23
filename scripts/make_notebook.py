"""Write notebooks/Nobody_Wrote_This.ipynb. Run it afterwards with nbconvert to fill in the outputs.

It needs the messages, which are not published. The published notebook keeps the output of our own run.
"""
import nbformat as nbf

from common import RESULTS, ROOT, load_json, need_messages

CELLS = []


def md(text):
    CELLS.append(nbf.v4.new_markdown_cell(text.strip()))


def code(text):
    CELLS.append(nbf.v4.new_code_cell(text.strip()))


md("""
# Nobody wrote this

**Can you trust a model that learned only from data nobody wrote?**

AI agents invented thousands of short messages to a travel assistant that does not exist. In this notebook a small network learns from those messages only. Then it meets messages written by real people.

**This notebook is for reading, not for running.** Everything under the cells was saved when we ran it. Running it needs the messages. We do not publish them, because we cannot control how they would be used.

You do not need to know any machine learning. Read from top to bottom. Each part says what to look at.

*Personal project on synthetic data. Paulo Cavallo, PhD. The messages were written by Claude.*
""")
md("""
## 1. Get the messages

This cell reads the invented messages from the project folder. They are not in the published version, so there it stops here.
""")
code('''
import json, random, urllib.request
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer

folder = next((p for p in (Path("."), Path("..")) if (p / "data" / "invented").exists()), None)
if folder is None:
    raise SystemExit("This step needs the messages, which are not published.")

def read(path):
    return (folder / path).read_text(encoding="utf-8")

def lines(text):
    return [json.loads(line) for line in text.splitlines() if line.strip()]

LABELS = ["book_flight", "flight_status", "lost_luggage", "carry_on", "car_rental", "book_hotel", "travel_suggestion",
          "travel_alert", "restaurant_reservation", "cancel_reservation", "confirm_reservation", "restaurant_reviews"]
ROUNDS = __ROUNDS__

names = [f"data/invented/round_{r:02d}/{label}.jsonl" for r in range(1, ROUNDS + 1) for label in LABELS]
invented = [m for name in names for m in lines(read(name))]
removed = set(json.loads(read("data/excluded_ids.json"))["ids"])   # too close to a real message
invented = [m for m in invented if m["id"] not in removed]
print(f"{len(invented):,} invented messages, {len(LABELS)} things a person might want")
''')
md("Here are ten of the shorter ones, picked at random. Nobody ever typed these. Would you have guessed?")
code('''
random.seed(3)
for m in random.sample([m for m in invented if len(m["text"]) < 90], 10):
    print(f"{m['intent']:>23}  |  {m['text']}")
''')
md("""
## 2. Keep some messages aside

We hide one message in ten from the network. Later we use the hidden ones as a fair check, because the network has never seen them.
""")
code('''
random.seed(7)
random.shuffle(invented)
cut = len(invented) // 10
hidden, training = invented[:cut], invented[cut:]
print(f"{len(training):,} to learn from, {len(hidden):,} hidden")
''')
md("""
## 3. Turn words into numbers

A network cannot read. So we count words and pairs of words. Each message becomes a long row of numbers, almost all of them zero. Rare words count more than common ones. You can skip the code.
""")
code('''
counter = TfidfVectorizer(ngram_range=(1, 2), max_features=6000, sublinear_tf=True, token_pattern=r"(?u)\\b\\w+\\b")
counter.fit([m["text"] for m in training])

def to_numbers(texts):
    return torch.tensor(counter.transform(texts).toarray(), dtype=torch.float32)

def to_answers(messages):
    return torch.tensor([LABELS.index(m["intent"]) for m in messages])

example = "where is my bag"
row = to_numbers([example])[0]
print(f"'{example}' became {len(row):,} numbers. The ones that are not zero:")
for i in row.nonzero().flatten():
    print(f"   {counter.get_feature_names_out()[i]:<10} {row[i]:.2f}")
''')
md("""
## 4. Train the network

The network is two layers of adjustable knobs, called weights. Training repeats four steps:

1. Guess.
2. Measure how wrong the guess was. That number is the **loss**.
3. Work out which knobs caused the mistake.
4. Turn each knob a little.

You can skip the code. Look at how the loss falls.
""")
code('''
def train(messages, answers, passes=__EPOCHS__, seed=0):
    torch.manual_seed(seed)
    x = to_numbers([m["text"] for m in messages])
    network = torch.nn.Sequential(
        torch.nn.Linear(x.shape[1], 64),     # 6,000 word counts in, 64 numbers out
        torch.nn.ReLU(),                     # keep only the positive ones
        torch.nn.Dropout(__DROPOUT__),                # hide some at random, so it cannot memorize
        torch.nn.Linear(64, len(LABELS)))    # 12 scores, one for each thing a person might want
    adjust = torch.optim.Adam(network.parameters(), lr=__LR__)
    measure = torch.nn.CrossEntropyLoss()
    history = []
    for _ in range(passes):
        total = 0
        for batch in torch.randperm(len(x)).split(64):
            loss = measure(network(x[batch]), answers[batch])   # 1 and 2: guess, measure
            adjust.zero_grad()
            loss.backward()                                     # 3: which knobs caused it
            adjust.step()                                       # 4: turn each one a little
            total += loss.item() * len(batch)
        history.append(total / len(x))
    network.eval()
    return network, history

network, history = train(training, to_answers(training))

plt.figure(figsize=(8, 3.5))
plt.plot(range(1, len(history) + 1), history, color="#0072B2", lw=2)
plt.title("The network gets less wrong with every pass", loc="left", fontweight="bold")
plt.xlabel("Passes over the messages"); plt.ylabel("Loss (how wrong)")
plt.gca().spines[["top", "right"]].set_visible(False)
plt.show()
''')
md("""
## 5. Now meet real people

The first score uses the hidden invented messages. The second uses 600 messages written by paid crowd workers as requests to an assistant (CLINC150, Larson et al., 2019, CC BY 3.0). They are written by humans, but they are not live customer traffic.

**Which score would you show your boss?** The first test is made of the same kind of messages the network learned from. The second is the one that counts. Here the two land fairly close, because the hidden messages and the training messages come from the same writers. We only know that because we had real messages to check with.
""")
code('''
if (folder / "data" / "real" / "test.jsonl").exists():
    real, off_topic = lines(read("data/real/test.jsonl")), lines(read("data/real/off_topic.jsonl"))
else:
    raw = json.load(urllib.request.urlopen("https://raw.githubusercontent.com/clinc/oos-eval/master/data/data_full.json", timeout=120))
    real = [{"text": t, "intent": y} for part in ("val", "test") for t, y in raw[part] if y in LABELS]
    off_topic = [{"text": t} for part in ("oos_val", "oos_test") for t, _ in raw[part]]

def ask(network, messages):
    """Return the network's guess for each message and how sure it is."""
    with torch.no_grad():
        chances = torch.softmax(network(to_numbers([m["text"] for m in messages])), dim=1)
    return chances.argmax(1), chances.max(1).values

for name, messages in (("hidden invented messages", hidden), ("messages from real people", real)):
    guess, sure = ask(network, messages)
    print(f"{(guess == to_answers(messages)).float().mean():.1%} right on {len(messages)} {name}")
print("8.3% would be pure guessing")
''')
md("""
This is one network trained once. The README reports the average of five, so its number is a little different.

## 6. Let it say "I am not sure"

A useful assistant does not answer everything. We only let the network answer when it is sure enough. Otherwise it says **"let me get a person"**.

To make it hard, we also send it real messages about something else entirely. The right move is to hand over every one of those.

The first line of the cell sets how sure it must be: 70% here. The chart shows what happens at every other setting. What do you gain by being stricter? What do you lose?
""")
code('''
how_sure = 0.70

guess, sure = ask(network, real)
right = guess == to_answers(real)
_, sure_off = ask(network, off_topic)

answers = sure >= how_sure
print(f"It answers {answers.float().mean():.0%} of the real travel messages by itself")
print(f"When it answers, it is right {right[answers].float().mean():.0%} of the time")
print(f"It wrongly answers {(sure_off >= how_sure).float().mean():.0%} of the messages about something else")
wrong_off = (sure_off >= how_sure).float().mean()
print(f"If half of all messages are about something else, {right[answers].sum() / (answers.sum() + wrong_off * len(real)):.0%} of its answers are right. The goal in this project was 95%")

steps = np.append(np.arange(0, 1, 0.02), [0.99, 0.999])
plt.figure(figsize=(8, 3.8))
plt.plot(steps, [(sure >= s).float().mean() for s in steps], color="#0072B2", lw=2, label="travel messages it answers alone")
plt.plot(steps, [(sure_off >= s).float().mean() for s in steps], color="#D55E00", lw=2, ls="--", label="other messages it wrongly answers")
plt.axvline(how_sure, color="black", lw=1)
plt.title("Being stricter means fewer mistakes and more work for people", loc="left", fontweight="bold")
plt.xlabel("How sure it must be before it answers"); plt.ylabel("Share of messages"); plt.legend(frameon=False)
plt.gca().spines[["top", "right"]].set_visible(False)
plt.show()
''')
md("""
## 7. Backpropagation: a big mistake sends back a big correction

This is the most important cell. "Backpropagation" is step 3 of training: working out how much each knob should turn.

We take two hidden messages. The network got one **right** and the other **wrong**, and it was equally sure about both. We picked the wrong one by hand from its most confident mistakes, because nobody would argue about its label. For each one we ask: how hard does the network want to turn its knobs?

You can skip the code. Look at the two pictures.
""")
code('''
answers_hidden = to_answers(hidden)
guess, sure = ask(network, hidden)
mistakes = sorted((i for i in range(len(hidden)) if guess[i] != answers_hidden[i]), key=lambda i: -sure[i])
bad = next((i for i in mistakes if hidden[i]["id"] == "r02-travel_alert-031"), mistakes[0])                            # chosen by hand from the most confident mistakes
good = min((i for i in range(len(hidden)) if guess[i] == answers_hidden[i]), key=lambda i: abs(sure[i] - sure[bad]))   # just as sure, but right

def correction(i):
    """Send one message through, measure the loss, and collect the push on every knob."""
    network.zero_grad()
    scores = network(to_numbers([hidden[i]["text"]]))
    scores.retain_grad()
    loss = torch.nn.functional.cross_entropy(scores, answers_hidden[i:i + 1])
    loss.backward()
    all_knobs = torch.cat([knob.grad.flatten() for knob in network.parameters()])
    return loss.item(), -scores.grad[0], all_knobs.norm().item()

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True, sharex=True)
size = {}
for ax, i, title in ((axes[0], good, "RIGHT and sure"), (axes[1], bad, "WRONG and sure")):
    loss, push, size[title] = correction(i)
    print(f"{title}: {hidden[i]['text']!r}")
    print(f"   the label says {hidden[i]['intent']}, the network says {LABELS[guess[i]]} ({sure[i]:.0%} sure)")
    print(f"   loss {loss:.3f}, size of the correction {size[title]:.3f}\\n")
    ax.barh(LABELS, push, color=["#0072B2" if p > 0 else "#D55E00" for p in push])
    ax.axvline(0, color="black", lw=0.8)
    ax.set_title(title, loc="left", fontweight="bold")
    ax.set_xlabel("push down   |   push up")
    ax.spines[["top", "right"]].set_visible(False)
axes[0].invert_yaxis()
plt.tight_layout(); plt.show()
print(f"The mistake sends back a correction about {size['WRONG and sure'] / size['RIGHT and sure']:,.0f} times bigger.")
''')
md("""
**How to read the picture.** Each bar is a message to one answer: score higher, or score lower. On the left there is almost nothing to fix. On the right the network is told to lower the answer it was so sure about, and to raise the one it missed.

That is all "learning" is here. Right answers change almost nothing. Confident mistakes change a lot.

The same number, the loss, has a second use. That is the last section.

## 8. Use the loss to find wrong labels

People make labeling mistakes, and so do AI agents. Here we break 4% of the labels on purpose, at random. Sometimes the network is right and the label is wrong. So we ask the network which messages surprise it most. We only ask about messages it did **not** train on, so we train five networks. Each one judges the fifth of the messages it never saw.

You can skip this code too. Random mistakes are easy to spot. Believable ones are harder: that number is in `docs/VALIDATION-REPORT.md`.
""")
code('''
random.seed(0)
some = [m for m in invented if m["round"] <= 4]
flipped = set(random.sample(range(len(some)), round(0.04 * len(some))))
labels = to_answers(some)
for i in flipped:
    labels[i] = random.choice([k for k in range(12) if k != labels[i]])

surprise = torch.zeros(len(some))
order = torch.randperm(len(some), generator=torch.Generator().manual_seed(0))
for part in order.chunk(5):                                 # judge one fifth, train on the other four
    rest = torch.tensor(sorted(set(range(len(some))) - set(part.tolist())))
    judge, _ = train([some[i] for i in rest], labels[rest])
    with torch.no_grad():
        scores = judge(to_numbers([some[i]["text"] for i in part]))
    surprise[part] = torch.nn.functional.cross_entropy(scores, labels[part], reduction="none")

ranking = surprise.argsort(descending=True).tolist()
for share in (0.04, 0.08):
    top = ranking[:round(share * len(some))]
    found = len(flipped & set(top)) / len(flipped)
    print(f"Read the {len(top)} most surprising messages ({share:.0%}) and you find {found:.0%} of the wrong labels. Random reading finds {share:.0%}.")
''')
md("""
## What to take away

- A model can learn a lot from messages nobody wrote. But test it on messages somebody did write.
- Let it hand over when it is not sure, and check that rule on real messages too.
- Loss is useful twice: it teaches the network, and it points at the labels worth a second look.

The full results, with ranges, are in `docs/VALIDATION-REPORT.md`. What the independent reviewers found is in `docs/reviews/`.
""")


def main():
    need_messages()
    settings, rounds = load_json(RESULTS / "settings.json")["small"], load_json(RESULTS / "exp1_invented_vs_real.json")["plain_rounds"]
    nb = nbf.v4.new_notebook(cells=CELLS, metadata={"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                                                    "language_info": {"name": "python"}})
    for i, c in enumerate(nb.cells):
        c["id"] = f"cell-{i:02d}"
        for k, v in {"__ROUNDS__": rounds, "__EPOCHS__": settings["epochs"], "__DROPOUT__": settings["dropout"], "__LR__": settings["lr"]}.items():
            c["source"] = c["source"].replace(k, str(v))
    path = ROOT / "notebooks" / "Nobody_Wrote_This.ipynb"
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        nbf.write(nb, f)
    print("written:", path.relative_to(ROOT))


if __name__ == "__main__":
    main()
