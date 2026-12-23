import numpy as np
import torch

from common import LABELS
from train import FineTuned, SavedNet, SmallNet, n_epochs

TEXTS = [f"{w} {x}" for w in ("plane", "gate", "bag", "cabin", "car", "room", "museum", "danger", "table", "cancel", "confirm", "tasty")
         for x in ("please", "now", "today thanks", "help me")]
Y = [l for l in LABELS for _ in range(4)]


def test_small_net_learns_repeats_and_saves(tmp_path):
    a = SmallNet(0, min_updates=100).fit(TEXTS, Y)
    p = a.proba(TEXTS)
    assert p.shape == (48, 12) and np.allclose(p.sum(1), 1, atol=1e-4)
    assert [LABELS[i] for i in p.argmax(1)] == Y
    assert np.allclose(p, SmallNet(0, min_updates=100).fit(TEXTS, Y).proba(TEXTS))
    a.save(tmp_path / "net.npz")
    assert np.allclose(p, SavedNet(tmp_path / "net.npz").proba(TEXTS), atol=1e-4)


def test_small_sets_get_extra_passes():
    cfg = {"batch": 64, "epochs": 30, "min_updates": 1000}
    assert n_epochs(120, cfg) == 500 and n_epochs(64000, cfg) == 30


def test_length_batches_use_every_message_once():
    texts = ["x" * (i % 37 + 1) for i in range(1203)]
    torch.manual_seed(0)
    batches = FineTuned._batches(texts, 32)
    assert sorted(torch.cat(batches).tolist()) == list(range(1203)) and len(batches) == 38
