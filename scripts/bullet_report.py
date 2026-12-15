"""Report weak bullets in cv.yaml. It only informs: it never edits cv.yaml and exits 0.

Usage: bullet_report.py cv.yaml --out build/bullets.md

For the variants backend, ai and fde, lists the highlights of work, projects and
volunteer that carry a flag:
  no-number    the text has no digit
  lead-verb    the first word is Led, Managed, Supervised, Headed or Oversaw
  long         the text has more than 40 words
and the work entries (not compact, not earlier) that carry no-company-line: no summary.
"""

import argparse
import re
import sys

from cvlib import CVError, load_cv, resolve, validate_cv

VARIANTS = ("backend", "ai", "fde")
LEAD_VERBS = {"led", "managed", "supervised", "headed", "oversaw"}
MAX_WORDS = 40


def bullet_flags(text):
    words = text.split()
    flags = []
    if not re.search(r"\d", text):
        flags.append("no-number")
    if words and words[0].strip(".,;:").casefold() in LEAD_VERBS:
        flags.append("lead-verb")
    if len(words) > MAX_WORDS:
        flags.append("long")
    return flags


def _items(model):
    """Yield (entry label, kind, data) for every entry that has highlights or needs a summary."""
    for w in model["work"]:
        yield w["name"], w, True
    for p in model["projects"]:
        yield p["name"], p, False
    for v in model["volunteer"]:
        yield v["organization"], v, False


def variant_rows(model):
    """Return (bullet count, flagged rows) for one resolved variant."""
    count, rows = 0, []
    for label, entry, is_work in _items(model):
        if is_work and not entry.get("compact") and not entry.get("earlier") and not entry.get("summary"):
            rows.append((label, ["no-company-line"], ""))
        for h in entry.get("highlights", []):
            count += 1
            flags = bullet_flags(h["text"])
            if flags:
                rows.append((label, flags, h["text"]))
    return count, rows


def _cell(text):
    return text.replace("|", "\\|").replace("\n", " ")


def build_report(doc, variants=VARIANTS):
    lines = []
    for variant in variants:
        count, rows = variant_rows(resolve(doc, variant))
        flagged = sum(1 for r in rows if r[2])
        lines += [f"## {variant}", "", f"{count} bullets, {flagged} flagged", ""]
        if rows:
            lines += ["| Entry | Flags | Text |", "|---|---|---|"]
            lines += [f"| {_cell(label)} | {', '.join(flags)} | {_cell(text)} |" for label, flags, text in rows]
            lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", help="path to cv.yaml")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    try:
        doc = load_cv(args.source)
        validate_cv(doc)
        report = build_report(doc)
    except CVError as err:
        print(f"bullet_report: {err}", file=sys.stderr)
        return 1
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(report)
    print(f"bullet_report: wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
