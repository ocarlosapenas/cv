import copy

import yaml

from bullet_report import build_report, bullet_flags, main, variant_rows
from cvlib import resolve


def _model(doc, variant="backend"):
    return resolve(doc, variant)


def test_no_number_flag():
    assert bullet_flags("Wrote the release runbooks.") == ["no-number"]


def test_lead_verb_flag_ignores_case():
    assert bullet_flags("led a team of 5 engineers.") == ["lead-verb"]
    assert bullet_flags("Oversaw 3 releases.") == ["lead-verb"]


def test_long_flag_over_forty_words():
    assert bullet_flags(" ".join(["word"] * 40) + " 1") == ["long"]
    assert bullet_flags(" ".join(["word"] * 41) + " 1") == ["long"]
    assert bullet_flags(" ".join(["word"] * 39) + " 1") == []


def test_clean_bullet_has_no_flag():
    assert bullet_flags("Cut the build time by 40 percent.") == []


def test_no_company_line_for_full_work_entry_only(doc):
    del doc["work"][0]["summary"]
    count, rows = variant_rows(_model(doc))
    assert ("Acme Corp", ["no-company-line"], "") in rows
    assert not any(r[0] == "Old Co" for r in rows)


def test_earlier_entry_is_not_asked_for_a_company_line(doc):
    del doc["work"][0]["summary"]
    doc["work"][0]["earlier"] = True
    _, rows = variant_rows(_model(doc))
    assert not any(r[1] == ["no-company-line"] for r in rows)


def test_unflagged_item_is_not_listed(doc):
    count, rows = variant_rows(_model(doc))
    assert count == 2
    assert rows == []
    assert "| Acme Corp |" not in build_report(doc, ["backend"])


def test_counts_line_and_table(doc):
    doc["work"][0]["highlights"].append("Led the migration.")
    report = build_report(doc, ["backend"])
    assert "## backend" in report
    assert "3 bullets, 1 flagged" in report
    assert "| Acme Corp | no-number, lead-verb | Led the migration. |" in report


def test_shared_bullet_appears_in_each_variant(doc):
    doc["work"][0]["highlights"].append("Led the migration.")
    report = build_report(doc, ["backend", "ai"])
    assert report.count("| Acme Corp | no-number, lead-verb | Led the migration. |") == 2


def test_main_exits_zero_with_flagged_items(doc, tmp_path, capsys):
    doc = copy.deepcopy(doc)
    doc["meta"]["variants"]["fde"] = {"sections": ["summary", "work"], "max_pages": 2}
    doc["work"][0]["highlights"].append("Led the migration.")
    source = tmp_path / "cv.yaml"
    source.write_text(yaml.safe_dump(doc), encoding="utf-8")
    out = tmp_path / "bullets.md"
    assert main([str(source), "--out", str(out)]) == 0
    assert "1 flagged" in out.read_text(encoding="utf-8")
