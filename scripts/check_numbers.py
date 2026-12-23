"""Check that every percentage and large count in the documents exists in a results file.

Prints anything it cannot find. A person or agent then decides whether it is a plan figure, a rule or a mistake.
python scripts/check_numbers.py README.md docs/PLAYBOOK.md ...
"""
import json
import re
import sys

from common import RESULTS, ROOT

DEFAULT = ["README.md", "docs/PLAYBOOK.md", "docs/VALIDATION-REPORT.md", "docs/DATA-CARD.md", "MORNING-REPORT.md", "FOR-PAULO.md"]


def values(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from values(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from values(v)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        yield float(obj)


def known():
    shares, counts = set(), set()
    for p in RESULTS.rglob("*.json"):
        data = json.loads(p.read_text(encoding="utf-8"))
        for m in data.get("models", {}).values() if isinstance(data.get("models"), dict) else []:
            m.pop("curve", None)  # a curve holds every percentage, so it would hide mistakes
        data.pop("curve", None)
        for v in values(data):
            if abs(v) <= 1:
                shares |= {f"{abs(100 * v):.1f}", f"{abs(100 * v):.0f}"}
            if v == int(v):
                counts.add(int(v))
    return shares, counts


def main(paths):
    shares, counts = known()
    missing = 0
    for name in paths:
        path = ROOT / name
        if not path.exists():
            continue
        for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for m in re.finditer(r"(?<![\w.])(\d+(?:\.\d+)?)(%| points?\b)", line):
                if m.group(1) not in shares:
                    missing += 1
                    print(f"{name}:{n} {m.group(0)} not in any results file | {line.strip()[:110]}")
            for m in re.finditer(r"(?<![\w.,])(\d{1,3}(?:,\d{3})+)(?![\d,])", line):
                if int(m.group(1).replace(",", "")) not in counts:
                    missing += 1
                    print(f"{name}:{n} {m.group(0)} not in any results file | {line.strip()[:110]}")
    print(f"{missing} numbers to look at")


if __name__ == "__main__":
    main(sys.argv[1:] or DEFAULT)
