"""The two models. Both take plain text in and give 12 probabilities out.

SmallNet       word and word-pair counts (TF-IDF), one hidden layer of 64, 12 outputs
FineTuned      distilbert-base-uncased, which already knows English, trained on the same messages
"""
import json
import os

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from torch import nn

from common import LABEL_ID, LABELS

torch.set_num_threads(min(8, os.cpu_count() or 1))
SMALL = {"features": 6000, "hidden": 64, "lr": 0.003, "epochs": 30, "dropout": 0.3, "batch": 64, "min_updates": 1000}
FINE = {"base": "distilbert-base-uncased", "lr": 5e-5, "epochs": 3, "batch": 32, "max_length": 64, "weight_decay": 0.01, "min_updates": 200}


def n_epochs(n, cfg):
    """Small sets get extra passes, so every model gets at least min_updates steps."""
    per_epoch = int(np.ceil(n / cfg["batch"]))
    return max(cfg["epochs"], int(np.ceil(cfg["min_updates"] / per_epoch)))


class SmallNet:
    def __init__(self, seed=0, **changes):
        self.cfg = {**SMALL, **changes}
        self.seed = seed
        self.history = []

    def fit(self, texts, labels):
        torch.manual_seed(self.seed)
        c = self.cfg
        self.vec = TfidfVectorizer(ngram_range=(1, 2), max_features=c["features"], sublinear_tf=True,
                                   token_pattern=c.get("words", r"(?u)\b\w+\b"))
        x = torch.tensor(self.vec.fit_transform(texts).toarray(), dtype=torch.float32)
        y = torch.tensor([LABEL_ID[l] for l in labels])
        self.net = nn.Sequential(nn.Linear(x.shape[1], c["hidden"]), nn.ReLU(), nn.Dropout(c["dropout"]),
                                 nn.Linear(c["hidden"], len(LABELS)))
        opt = torch.optim.Adam(self.net.parameters(), lr=c["lr"])
        loss_fn = nn.CrossEntropyLoss()
        for _ in range(n_epochs(len(x), c)):
            self.net.train()
            total = 0.0
            for idx in torch.randperm(len(x)).split(c["batch"]):
                opt.zero_grad()
                loss = loss_fn(self.net(x[idx]), y[idx])
                loss.backward()
                opt.step()
                total += loss.item() * len(idx)
            self.history.append(total / len(x))
        return self

    def proba(self, texts):
        self.net.eval()
        with torch.no_grad():
            x = torch.tensor(self.vec.transform(texts).toarray(), dtype=torch.float32)
            return torch.softmax(self.net(x), 1).numpy()

    def save(self, path):
        first, last = self.net[0], self.net[3]
        vocab = sorted(self.vec.vocabulary_, key=self.vec.vocabulary_.get)
        np.savez_compressed(path, vocab=json.dumps(vocab, ensure_ascii=False), idf=self.vec.idf_.astype(np.float32),
                            w1=first.weight.detach().numpy(), b1=first.bias.detach().numpy(),
                            w2=last.weight.detach().numpy(), b2=last.bias.detach().numpy())


class SavedNet:
    """The small network again, in numpy only, read from a file."""

    def __init__(self, path):
        z = np.load(path)
        self.vocab = {w: i for i, w in enumerate(json.loads(str(z["vocab"])))}
        self.idf, self.w1, self.b1, self.w2, self.b2 = (z[k] for k in ("idf", "w1", "b1", "w2", "b2"))
        self.cut = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b").build_analyzer()

    def proba(self, texts):
        x = np.zeros((len(texts), len(self.idf)), dtype=np.float32)
        for r, t in enumerate(texts):
            for w in self.cut(t):
                if w in self.vocab:
                    x[r, self.vocab[w]] += 1
        x = np.where(x > 0, 1 + np.log(np.maximum(x, 1)), 0) * self.idf
        x = x / np.maximum(np.linalg.norm(x, axis=1, keepdims=True), 1e-12)
        z = np.maximum(x @ self.w1.T + self.b1, 0) @ self.w2.T + self.b2
        e = np.exp(z - z.max(1, keepdims=True))
        return e / e.sum(1, keepdims=True)


class FineTuned:
    def __init__(self, seed=0, **changes):
        self.cfg = {**FINE, **changes}
        self.seed = seed
        self.history = []

    def fit(self, texts, labels):
        from transformers import AutoModelForSequenceClassification, AutoTokenizer
        from transformers.utils import logging
        logging.set_verbosity_error()
        logging.disable_progress_bar()
        torch.manual_seed(self.seed)
        c = self.cfg
        self.tok = AutoTokenizer.from_pretrained(c["base"])
        self.net = AutoModelForSequenceClassification.from_pretrained(c["base"], num_labels=len(LABELS))
        y = torch.tensor([LABEL_ID[l] for l in labels])
        opt = torch.optim.AdamW(self.net.parameters(), lr=c["lr"], weight_decay=c["weight_decay"], fused=True)
        epochs = n_epochs(len(texts), c)
        steps = epochs * int(np.ceil(len(texts) / c["batch"]))
        sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / (0.1 * steps)) * max(0.0, 1 - s / steps))
        loss_fn = nn.CrossEntropyLoss()
        for _ in range(epochs):
            self.net.train()
            total = 0.0
            for idx in self._batches(texts, c["batch"]):
                enc = self._encode([texts[i] for i in idx])
                opt.zero_grad()
                loss = loss_fn(self.net(**enc).logits, y[idx])
                loss.backward()
                nn.utils.clip_grad_norm_(self.net.parameters(), 1.0)
                opt.step()
                sched.step()
                total += loss.item() * len(idx)
            self.history.append(total / len(texts))
        return self

    @staticmethod
    def _batches(texts, size):
        """Random batches of messages with similar length, so short ones are not padded to the length of long ones."""
        out = []
        for part in torch.randperm(len(texts)).split(size * 16):
            part = part[torch.argsort(torch.tensor([len(texts[i]) for i in part]), stable=True)]
            out += list(part.split(size))
        return [out[i] for i in torch.randperm(len(out))]

    def _encode(self, texts):
        return self.tok(texts, padding=True, truncation=True, max_length=self.cfg["max_length"], return_tensors="pt")

    def proba(self, texts):
        self.net.eval()
        order = np.argsort([len(t) for t in texts])
        out = np.zeros((len(texts), len(LABELS)), dtype=np.float32)
        with torch.no_grad():
            for idx in np.array_split(order, max(1, len(texts) // 64)):
                out[idx] = torch.softmax(self.net(**self._encode([texts[i] for i in idx])).logits, 1).numpy()
        return out


MODELS = {"small": SmallNet, "fine": FineTuned}
