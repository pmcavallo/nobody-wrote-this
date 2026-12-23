"""Compare every invented message with every real one, and with the sealed attack set. Prints counts only.

Any invented message that is an exact or near copy of a real one goes on the list
data/excluded_ids.json and is left out of all training. This also catches short messages
that anyone would type the same way. Training messages that nearly copy a sealed attack
message are left out too, in the same way for every training set.
It needs the messages, which are not published. It stays here as a record of the method.
"""
import numpy as np

from common import INVENTED, load_set, need_messages, NEAR_COPY, RESULTS, ROOT, TEMPLATES, flat, load_real, overlap_matrix, read_jsonl, save_json


def main():
    need_messages()
    real = [r["text"] for part in ("train", "test", "off_topic") for r in load_real(part)]
    real_flat = {flat(t) for t in real}
    sets = {p.name: [r for f in sorted(p.glob("*.jsonl")) for r in read_jsonl(f)] for p in sorted(INVENTED.iterdir()) if p.is_dir()}
    sets["templates"] = [r for f in sorted(TEMPLATES.glob("*.jsonl")) for r in read_jsonl(f)]
    sealed = [r["text"] for r in load_set("attack_b", keep_excluded=True)]
    counts, ids = {}, []
    for name, rows in sets.items():
        if not rows:
            continue
        exact = np.array([flat(r["text"]) in real_flat for r in rows])
        near = overlap_matrix([r["text"] for r in rows], real).max(1) >= NEAR_COPY
        attack = overlap_matrix([r["text"] for r in rows], sealed).max(1) >= NEAR_COPY if sealed else np.zeros(len(rows), dtype=bool)
        if name == "attack_a":
            attack[:] = False  # both attack sets are tests, so the overlap is reported by check_round.py instead
        bad_rows = near | exact | attack
        counts[name] = {"messages": len(rows), "exact_copies": int(exact.sum()), "near_copies_only": int((near & ~exact).sum()),
                        "near_copies_of_the_sealed_attack": int(attack.sum()), "removed": int(bad_rows.sum())}
        ids += [r["id"] for r, bad in zip(rows, bad_rows) if bad]
    if sealed:
        near = overlap_matrix(sealed, real).max(1) >= NEAR_COPY
        counts["attack_b (sealed)"] = {"messages": len(sealed), "exact_copies": int(sum(flat(t) in real_flat for t in sealed)),
                                       "exact_or_near_copies": int(near.sum())}
    save_json(ROOT / "data" / "excluded_ids.json", {"why": "exact or near copy of a real message or of a sealed attack message", "ids": ids})
    save_json(RESULTS / "leak_check.json", {"compared_with_real_messages": len(real), "sets": counts, "removed_in_total": len(ids),
                                          "written_one_by_one_in_total": sum(c["messages"] for name, c in counts.items() if name != "templates")})
    for name, c in counts.items():
        print(name, c)


if __name__ == "__main__":
    main()
