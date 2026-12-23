"""Compare every invented message with every real one. Prints counts only.

Any invented message that is an exact or near copy of a real one goes on the list
data/excluded_ids.json and is left out of all training. This also catches short messages
that anyone would type the same way.
"""
import numpy as np

from common import INVENTED, NEAR_COPY, RESULTS, ROOT, TEMPLATES, flat, load_real, overlap_matrix, read_jsonl, save_json


def main():
    real = [r["text"] for part in ("train", "test", "off_topic") for r in load_real(part)]
    real_flat = {flat(t) for t in real}
    sets = {p.name: [r for f in sorted(p.glob("*.jsonl")) for r in read_jsonl(f)] for p in sorted(INVENTED.iterdir()) if p.is_dir()}
    sets["templates"] = [r for f in sorted(TEMPLATES.glob("*.jsonl")) for r in read_jsonl(f)]
    counts, ids = {}, []
    for name, rows in sets.items():
        if not rows:
            continue
        exact = np.array([flat(r["text"]) in real_flat for r in rows])
        near = overlap_matrix([r["text"] for r in rows], real).max(1) >= NEAR_COPY
        counts[name] = {"messages": len(rows), "exact_copies": int(exact.sum()), "near_copies_only": int((near & ~exact).sum()),
                        "removed": int((near | exact).sum())}
        ids += [r["id"] for r, bad in zip(rows, near | exact) if bad]
    save_json(ROOT / "data" / "excluded_ids.json", {"why": "exact or near copy of a real message", "ids": ids})
    save_json(RESULTS / "leak_check.json", {"compared_with_real_messages": len(real), "sets": counts, "removed_in_total": len(ids)})
    for name, c in counts.items():
        print(name, c)


if __name__ == "__main__":
    main()
