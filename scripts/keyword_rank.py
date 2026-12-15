"""Rank terms across many job descriptions and show the evidence for each.

Usage: keyword_rank.py --report build/skills.json --config skills.yaml --out build/keywords.md <jobs dir>

Reads every *.txt file in the directory (one job description per file). A term counts once
per job, under its canonical name. The table lists, for each term, in how many jobs it
appears, the share of jobs, and the years of evidence from the report ("gap" when there
is none). It matches words, it does not read intent.
"""

import argparse
import json
import os
import sys

from match_job import find_terms
from skills import canonical, merge_configs, read_config


def _names(term, config):
    return [term, *config["aliases_of"].get(term, [])]


def rank(jobs, report, config):
    """Return rows (term, jobs, share, evidence) sorted by jobs, then by term."""
    years = {r["skill"].casefold(): r["years"] for r in report if r["months"] > 0 or r["confirmed"]}
    terms = {}
    for r in report:
        terms.setdefault(canonical(r["skill"], config).casefold(), canonical(r["skill"], config))
    for term in config["vocabulary"]:
        terms.setdefault(canonical(term, config).casefold(), canonical(term, config))
    counts = {}
    for text in jobs:
        for name in terms.values():
            variants = _names(name, config) + [t for t in config["vocabulary"] if canonical(t, config) == name]
            if find_terms(text, variants):
                counts[name] = counts.get(name, 0) + 1
    rows = [
        (name, n, round(100 * n / len(jobs)), years.get(name.casefold(), "gap"))
        for name, n in counts.items()
    ]
    return sorted(rows, key=lambda r: (-r[1], r[0].casefold()))


def render(rows, job_count):
    lines = [f"Jobs read: {job_count}", "", "| Term | Jobs | Share | Evidence |", "|---|---|---|---|"]
    lines += [f"| {term} | {n} | {share}% | {evidence} |" for term, n, share, evidence in rows]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--report", required=True)
    parser.add_argument("--config", action="append", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("directory")
    args = parser.parse_args(argv)
    paths = sorted(
        os.path.join(args.directory, f) for f in os.listdir(args.directory) if f.endswith(".txt")
    ) if os.path.isdir(args.directory) else []
    if not paths:
        print(f"keyword_rank: no *.txt job files in {args.directory}", file=sys.stderr)
        return 1
    jobs = []
    for path in paths:
        with open(path, encoding="utf-8") as fh:
            jobs.append(fh.read())
    with open(args.report, encoding="utf-8") as fh:
        report = json.load(fh)["skills"]
    config = merge_configs(*(read_config(path) for path in args.config))
    table = render(rank(jobs, report, config), len(jobs))
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(table)
    sys.stdout.write(table)
    return 0


if __name__ == "__main__":
    sys.exit(main())
