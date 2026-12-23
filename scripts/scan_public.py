"""Look for anything private before it is committed or published.

python scripts/scan_public.py            every tracked file
python scripts/scan_public.py --staged   files about to be committed (the pre-commit hook)
python scripts/scan_public.py --history  every version of every file, and every commit message

Private words are read from two local files that are never committed, so they do not appear here.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = {
    "email address": re.compile(r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}"),
    "ID number shape": re.compile(r"(?<![\d.])\d{3}-\d{2}-\d{4}(?!\d)"),
    "Windows path": re.compile(r"\b[A-Za-z]:[\\/]{1,2}(?:[Uu]sers|[Pp]rogram|[Tt]emp|[Ww]indows|My)"),
    "home path": re.compile(r"/(?:c/[Uu]sers|home|Users)/\w+"),
    "secret key": re.compile(r"\b(?:sk|pk|rk)-[A-Za-z0-9_-]{16,}|\bgh[pousr]_[A-Za-z0-9]{20,}|\bhf_[A-Za-z0-9]{20,}|\bAKIA[A-Z0-9]{16}\b|BEGIN [A-Z ]*PRIVATE KEY"),
    "password or token": re.compile(r"(?i)\b(?:password|passwd|api_key|apikey|secret|token)\s*[=:]\s*['\"][^'\"\s]{8,}['\"]"),
    "em dash": re.compile("[\u2014\u2015]"),
}
ALLOWED = {"noreply@anthropic.com"}
BLOCKED_FILES = re.compile(r"^(CLAUDE\.md|night-settings\.json|MORNING-REPORT\.md|FOR-PAULO\.md|PUSH-CHECKLIST\.md|handoffs/|\.claude/|data/real/|_scratch/|_review_scratch/|\.env)")


def git(*args, raw=False):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True).stdout
    return out if raw else out.decode("utf-8", "replace")


def ignored(paths):
    """The paths that .gitignore keeps out. A file added by force, or before the rule existed, shows up here."""
    out = subprocess.run(["git", "check-ignore", "--no-index", "--stdin", "-z"], cwd=ROOT, input="\0".join(paths).encode(), capture_output=True)
    if out.returncode > 1:
        sys.exit("scan stopped: git check-ignore failed")
    return set(filter(None, out.stdout.decode("utf-8", "replace").split("\0")))


def private_words():
    words = [os.environ.get("COMPUTERNAME", ""), os.environ.get("USERNAME", "")]
    rules = ROOT / "CLAUDE.md"
    if rules.exists():
        m = re.search(r"Never commit any of these words: (.+?)\.", rules.read_text(encoding="utf-8"))
        if not m:
            sys.exit("scan stopped: the private word list was not found in the local rules file")
        words += m.group(1).split(",")
    else:
        print("note: no local rules file here, so only the general patterns are checked")
    extra = ROOT / ".git" / "info" / "private_words"
    if extra.exists():
        words += extra.read_text(encoding="utf-8").splitlines()
    words = [w.strip() for w in words if w.strip()]
    return re.compile(r"(?i)(?<![A-Za-z])(?:" + "|".join(map(re.escape, words)) + r")(?![A-Za-z])") if words else None


def scan_text(text, private):
    text = re.sub(r"[A-Za-z0-9+/=]{300,}", "", text)  # embedded pictures and weights
    hits = []
    for name, rx in RULES.items():
        for m in rx.finditer(text):
            if m.group(0) not in ALLOWED:
                hits.append((text.count("\n", 0, m.start()) + 1, name))
    if private:
        for m in private.finditer(text):
            hits.append((text.count("\n", 0, m.start()) + 1, "private word"))
    return hits


def main(mode):
    private = private_words()
    found, checked = [], 0
    if mode == "--history":
        objects = git("rev-list", "--objects", "--all").splitlines()
        hidden = ignored(sorted({line.partition(" ")[2] for line in objects} - {""}))
        for line in objects:
            sha, _, path = line.partition(" ")
            if not path or git("cat-file", "-t", sha).strip() != "blob":
                continue
            if BLOCKED_FILES.match(path) or path in hidden:
                found.append((path, 0, "file that must never be committed"))
            data = git("cat-file", "blob", sha, raw=True)
            checked += 1
            if b"\0" not in data[:4000]:
                found += [(f"{path} ({sha[:8]})", n, why) for n, why in scan_text(data.decode("utf-8", "replace"), private)]
        messages = git("log", "--all", "--format=%H%n%B")
        for who in sorted(set(git("log", "--all", "--format=%an <%ae>%n%cn <%ce>").splitlines())):
            print("PUBLISHED WITH EVERY COMMIT, for the owner to accept or change:", re.sub(r"<(.).*@(.*)>", r"<\1...@\2>", who))
        found += [("commit messages", n, why) for n, why in scan_text(messages, private)]
    else:
        names = git("diff", "--cached", "--name-only", "--diff-filter=ACMR", "-z") if mode == "--staged" else git("ls-files", "-z")
        names = [n for n in names.split("\0") if n]
        hidden = ignored(names)
        for path in names:
            if BLOCKED_FILES.match(path) or path in hidden:
                found.append((path, 0, "file that must never be committed"))
                continue
            data = git("show", f":{path}", raw=True)
            checked += 1
            if len(data) > 10_000_000:
                found.append((path, 0, "over 10 MB"))
            found += [(path, n, "private word or pattern in the file name") for n, _ in scan_text(path, private)]
            if b"\0" not in data[:4000]:
                found += [(path, n, why) for n, why in scan_text(data.decode("utf-8", "replace"), private)]
    for path, n, why in found:
        print(f"BLOCKED {path}:{n} {why}")
    print(f"scan {mode or 'tracked'}: {checked} files checked, {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
