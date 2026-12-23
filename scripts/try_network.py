"""Let an attacker or a visitor test messages on the small network.

python scripts/try_network.py models/small_base.npz messages.txt     (one message per line)
"""
import sys

from common import LABELS
from train import SavedNet


def main(model, path):
    net = SavedNet(model)
    texts = [t.strip() for t in open(path, encoding="utf-8") if t.strip()]
    for text, p in zip(texts, net.proba(texts)):
        top = p.argsort()[::-1][:3]
        print(" | ".join(f"{LABELS[i]} {p[i]:.2f}" for i in top), "<-", text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
