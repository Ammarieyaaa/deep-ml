"""Helper for the deep-ml solutions repo.

Usage:
    python tools/progress.py new 1 "Matrix-Vector Dot Product" -c linear-algebra -d easy
    python tools/progress.py readme     # rebuild the progress section of README.md
    python tools/progress.py test       # run every solution (their example checks)
    python tools/progress.py check      # test + fail if README is out of date (used by CI)
"""

import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- PROGRESS:START -->", "<!-- PROGRESS:END -->"
DIFFICULTIES = ["easy", "medium", "hard"]
BADGE = {"easy": "🟢 Easy", "medium": "🟡 Medium", "hard": "🔴 Hard"}

TEMPLATE = '''"""
id: {id}
title: {title}
difficulty: {difficulty}
category: {category}
link: https://www.deep-ml.com/problems/{id}

Approach:
    TODO: explain the idea in 2-3 lines, in your own words.

Complexity:
    TODO: time / space
"""

import numpy as np


def solve():
    raise NotImplementedError


if __name__ == "__main__":
    # Paste the example(s) from the problem page here as checks.
    # assert solve(...) == ...
    print("ok")
'''


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def parse_header(path):
    """Read the `key: value` lines at the top of a solution's docstring."""
    meta = {}
    for line in path.read_text(encoding="utf-8").splitlines()[1:12]:
        m = re.match(r"^(id|title|difficulty|category|link):\s*(.+)$", line.strip())
        if m:
            meta[m.group(1)] = m.group(2).strip()
    if "id" not in meta:
        return None
    meta["id"] = int(meta["id"])
    meta["path"] = path.relative_to(ROOT).as_posix()
    return meta


def solutions():
    files = sorted((ROOT / "solutions").glob("*/*.py"))
    found = [m for m in map(parse_header, files) if m]
    return sorted(found, key=lambda m: m["id"])


def render(items):
    if not items:
        return "_No problems solved yet. The first one is coming soon._"
    by_diff = Counter(m.get("difficulty", "?") for m in items)
    by_cat = Counter(m.get("category", "?") for m in items)
    lines = [
        f"**Solved: {len(items)}** · "
        + " · ".join(f"{BADGE[d]}: {by_diff.get(d, 0)}" for d in DIFFICULTIES),
        "",
        "| Category | Solved |",
        "| --- | --- |",
        *[f"| {c} | {n} |" for c, n in sorted(by_cat.items())],
        "",
        "| # | Problem | Difficulty | Category | Solution |",
        "| --- | --- | --- | --- | --- |",
    ]
    for m in items:
        diff = BADGE.get(m.get("difficulty", ""), m.get("difficulty", "?"))
        lines.append(
            f"| {m['id']} | [{m.get('title', '?')}]({m.get('link', '')}) | {diff} "
            f"| {m.get('category', '?')} | [code]({m['path']}) |"
        )
    return "\n".join(lines)


def build_readme():
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    if START not in text or END not in text:
        sys.exit(f"README.md must contain {START} and {END}")
    head, rest = text.split(START, 1)
    _, tail = rest.split(END, 1)
    return f"{head}{START}\n{render(solutions())}\n{END}{tail}"


def cmd_readme(_):
    (ROOT / "README.md").write_text(build_readme(), encoding="utf-8")
    print(f"README updated ({len(solutions())} solutions).")


def cmd_new(args):
    if args.difficulty not in DIFFICULTIES:
        sys.exit(f"difficulty must be one of {DIFFICULTIES}")
    category = slugify(args.category).replace("_", "-")
    path = ROOT / "solutions" / category / f"{args.id:04d}_{slugify(args.title)}.py"
    if path.exists():
        sys.exit(f"Already exists: {path.relative_to(ROOT)}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        TEMPLATE.format(id=args.id, title=args.title,
                        difficulty=args.difficulty, category=category),
        encoding="utf-8",
    )
    print(f"Created {path.relative_to(ROOT)}")
    cmd_readme(args)


def cmd_test(_):
    failed = []
    for m in solutions():
        r = subprocess.run([sys.executable, m["path"]], cwd=ROOT,
                           capture_output=True, text=True)
        status = "PASS" if r.returncode == 0 else "FAIL"
        print(f"{status}  #{m['id']:<4} {m['path']}")
        if r.returncode:
            failed.append(m["path"])
            print("      " + (r.stderr.strip().splitlines() or ["?"])[-1])
    if failed:
        sys.exit(f"{len(failed)} solution(s) failed.")
    print("All solutions pass.")


def cmd_check(args):
    cmd_test(args)
    if build_readme() != (ROOT / "README.md").read_text(encoding="utf-8"):
        sys.exit("README is out of date: run `python tools/progress.py readme`.")
    print("README is up to date.")


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    n = sub.add_parser("new", help="create a solution file from the template")
    n.add_argument("id", type=int)
    n.add_argument("title")
    n.add_argument("-c", "--category", required=True)
    n.add_argument("-d", "--difficulty", required=True)
    n.set_defaults(func=cmd_new)
    for name, fn in [("readme", cmd_readme), ("test", cmd_test), ("check", cmd_check)]:
        sub.add_parser(name).set_defaults(func=fn)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
