import json

import pytest

from keyword_rank import main, rank, render
from skills import load_config

CONFIG = load_config({
    "aliases": {"PostgreSQL": ["Postgres"], "Vue.js": ["Vue"]},
    "vocabulary": ["Kubernetes", "Go", "Terraform"],
    "confirmed": {},
})

REPORT = [
    {"skill": "PostgreSQL", "months": 14, "years": 1.2, "where": ["Fleet"], "approx": False, "confirmed": None},
    {"skill": "Vue.js", "months": 30, "years": 2.5, "where": ["Acme"], "approx": False, "confirmed": None},
    {"skill": "Rust", "months": 0, "years": 0.0, "where": [], "approx": False, "confirmed": None},
]

JOBS = [
    "We need Postgres, Vue and Kubernetes. Postgres tuning is a plus.",
    "PostgreSQL and Kubernetes. Go is nice.",
    "Rust and Terraform.",
    "Kubernetes only.",
]


def test_term_counts_once_per_job_under_canonical_name():
    rows = {r[0]: r for r in rank(JOBS, REPORT, CONFIG)}
    assert rows["PostgreSQL"][1] == 2
    assert "Postgres" not in rows


def test_gap_when_no_evidence():
    rows = {r[0]: r for r in rank(JOBS, REPORT, CONFIG)}
    assert rows["Kubernetes"][3] == "gap"
    assert rows["Rust"][3] == "gap"
    assert rows["PostgreSQL"][3] == 1.2


def test_sorted_by_jobs_then_term_without_case():
    rows = rank(JOBS, REPORT, CONFIG)
    assert [r[0] for r in rows] == ["Kubernetes", "PostgreSQL", "Go", "Rust", "Terraform", "Vue.js"]
    assert [r[1] for r in rows] == [3, 2, 1, 1, 1, 1]


def test_share_is_a_whole_percent_of_jobs():
    rows = {r[0]: r for r in rank(JOBS, REPORT, CONFIG)}
    assert rows["Kubernetes"][2] == 75
    assert rows["PostgreSQL"][2] == 50
    assert rows["Go"][2] == 25


def test_terms_found_in_no_job_are_left_out():
    assert rank(["Kubernetes"], REPORT, CONFIG) == [("Kubernetes", 1, 100, "gap")]


def test_render_has_job_count_line_and_table():
    text = render([("Go", 1, 25, "gap")], 4)
    assert text.splitlines()[0] == "Jobs read: 4"
    assert "| Term | Jobs | Share | Evidence |" in text
    assert "| Go | 1 | 25% | gap |" in text


def _files(tmp_path, jobs):
    directory = tmp_path / "jobs"
    directory.mkdir()
    for i, text in enumerate(jobs):
        (directory / f"job{i}.txt").write_text(text, encoding="utf-8")
    (directory / "notes.md").write_text("Kubernetes", encoding="utf-8")
    report = tmp_path / "skills.json"
    report.write_text(json.dumps({"skills": REPORT}), encoding="utf-8")
    config = tmp_path / "skills.yaml"
    config.write_text("aliases:\n  PostgreSQL: [Postgres]\nvocabulary: [Kubernetes, Go]\n", encoding="utf-8")
    return directory, report, config


def test_main_writes_and_prints_the_table(tmp_path, capsys):
    directory, report, config = _files(tmp_path, JOBS[:2])
    out = tmp_path / "keywords.md"
    status = main(["--report", str(report), "--config", str(config), "--out", str(out), str(directory)])
    assert status == 0
    written = out.read_text(encoding="utf-8")
    assert written.startswith("Jobs read: 2\n")
    assert "| Kubernetes | 2 | 100% | gap |" in written
    assert capsys.readouterr().out == written


def test_empty_directory_exits_with_status_1(tmp_path, capsys):
    directory, report, config = _files(tmp_path, [])
    out = tmp_path / "keywords.md"
    status = main(["--report", str(report), "--config", str(config), "--out", str(out), str(directory)])
    assert status == 1
    assert "no *.txt job files" in capsys.readouterr().err
    assert not out.exists()
