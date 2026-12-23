"""Put hand-written replacements in place. The new text always comes from a person or an agent, one message at a time.

python scripts/rewrite.py fixes.json      {"message id": "new text", ...}
"""
import json
import sys

from common import INVENTED, read_jsonl, write_jsonl


def main(path):
    with open(path, encoding="utf-8") as f:
        fixes = json.load(f)
    done = set()
    for p in INVENTED.rglob("*.jsonl"):
        rows = read_jsonl(p)
        hit = [r for r in rows if r["id"] in fixes]
        for r in hit:
            r["text"] = fixes[r["id"]]
            done.add(r["id"])
        if hit:
            write_jsonl(p, rows)
    print(f"{len(done)} rewritten; not found: {sorted(set(fixes) - done)}")


if __name__ == "__main__":
    main(sys.argv[1])
