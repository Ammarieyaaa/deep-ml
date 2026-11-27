"""Helper for the deep-ml solutions repo.

Usage:
    # a numbered problem from deep-ml.com/problems
    python tools/progress.py new 1 "Matrix-Vector Dot Product" -c linear-algebra -d easy
    # a step of the Deep-Path track (number = step number, category = unit)
    python tools/progress.py new 7 "As the crow flies" -c "Vectors and Matrices" -t deep-path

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
TRACKS = {"problems": "Problems", "deep-path": "Deep-Path"}
FIELDS = ["track", "id", "title", "difficulty", "category", "link"]

TEMPLATE = '''"""
{header}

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
        m = re.match(rf"^({'|'.join(FIELDS)}):\s*(.+)$", line.strip())
        if m:
            meta[m.group(1)] = m.group(2).strip()
    if "id" not in meta:
        return None
    meta["id"] = int(meta["id"])
    meta.setdefault("track", "problems")
    meta["path"] = path.relative_to(ROOT).as_posix()
    return meta


def solutions():
    files = sorted((ROOT / "solutions").rglob("*.py"))
    found = [m for m in map(parse_header, files) if m]
    return sorted(found, key=lambda m: (list(TRACKS).index(m["track"]), m["id"]))


def render_track(items, number_label):
    has_diff = any("difficulty" in m for m in items)
    by_cat = Counter(m.get("category", "?") for m in items)
    head = f"**Solved: {len(items)}**"
    if has_diff:
        by_diff = Counter(m.get("difficulty") for m in items)
        head += " · " + " · ".join(f"{BADGE[d]}: {by_diff.get(d, 0)}" for d in DIFFICULTIES)
    cols = [number_label, "Title"] + (["Difficulty"] if has_diff else []) + ["Category", "Solution"]
    lines = [
        head, "",
        "| Category | Solved |", "| --- | --- |",
        *[f"| {c} | {n} |" for c, n in sorted(by_cat.items())],
        "",
        "| " + " | ".join(cols) + " |",
        "|" + " --- |" * len(cols),
    ]
    for m in items:
        title = m.get("title", "?")
        if m.get("link"):
            title = f"[{title}]({m['link']})"
        row = [str(m["id"]), title]
        if has_diff:
            row.append(BADGE.get(m.get("difficulty", ""), "–"))
        row += [m.get("category", "?"), f"[code]({m['path']})"]
        lines.append("| " + " | ".join(row) + " |")
    return lines


def render(items):
    if not items:
        return "_No problems solved yet. The first one is coming soon._"
    lines = [f"**Total solved: {len(items)}**", ""]
    for track, name in TRACKS.items():
        group = [m for m in items if m["track"] == track]
        if group:
            label = "Step" if track == "deep-path" else "#"
            lines += [f"### {name}", "", *render_track(group, label), ""]
    return "\n".join(lines).rstrip()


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
    if args.difficulty and args.difficulty not in DIFFICULTIES:
        sys.exit(f"difficulty must be one of {DIFFICULTIES}")
    if args.track == "problems" and not args.difficulty:
        sys.exit("problems need a difficulty: -d easy|medium|hard")
    category = slugify(args.category).replace("_", "-")
    link = args.link
    if args.track == "problems":
        folder = ROOT / "solutions" / category
        link = link or f"https://www.deep-ml.com/problems/{args.id}"
    else:
        folder = ROOT / "solutions" / args.track / category
    path = folder / f"{args.id:04d}_{slugify(args.title)}.py"
    if path.exists():
        sys.exit(f"Already exists: {path.relative_to(ROOT)}")
    values = {"track": args.track, "id": args.id, "title": args.title,
              "difficulty": args.difficulty, "category": category, "link": link}
    header = "\n".join(f"{k}: {values[k]}" for k in FIELDS if values[k])
    folder.mkdir(parents=True, exist_ok=True)
    path.write_text(TEMPLATE.format(header=header), encoding="utf-8")
    print(f"Created {path.relative_to(ROOT)}")
    cmd_readme(args)


def cmd_test(_):
    failed = []
    for m in solutions():
        r = subprocess.run([sys.executable, m["path"]], cwd=ROOT,
                           capture_output=True, text=True)
        status = "PASS" if r.returncode == 0 else "FAIL"
        print(f"{status}  {m['track']:<9} {m['id']:<4} {m['path']}")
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
    n.add_argument("id", type=int, help="problem number, or step number for deep-path")
    n.add_argument("title")
    n.add_argument("-c", "--category", required=True, help="topic, or unit for deep-path")
    n.add_argument("-d", "--difficulty", help="easy | medium | hard (problems only)")
    n.add_argument("-t", "--track", choices=list(TRACKS), default="problems")
    n.add_argument("-l", "--link", help="page URL (optional)")
    n.set_defaults(func=cmd_new)
    for name, fn in [("readme", cmd_readme), ("test", cmd_test), ("check", cmd_check)]:
        sub.add_parser(name).set_defaults(func=fn)
    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
