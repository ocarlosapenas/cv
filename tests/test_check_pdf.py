import os

from check_pdf import (
    dates_detached,
    extra_tokens,
    forbidden_chars,
    headers_split_from_highlights,
    missing_bullets,
    missing_summary_items,
    parse_pdffonts,
    parse_pdfinfo,
    pdf_ua_declared,
    section_order_ok,
    version_on_every_page,
)
from cvlib import resolve

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")


def read_fixture(name):
    with open(os.path.join(FIXTURES, name), encoding="utf-8") as fh:
        return fh.read()


def good_text(model):
    """A raw-mode extraction that matches the model exactly."""
    lines = [model["basics"]["name"], model["basics"]["label"], model["basics"]["location_line"] + " | " + model["basics"]["email"]]
    for section in model["sections"]:
        lines.append(section["title"])
        if section["key"] == "summary":
            lines.append(model["basics"]["summary"])
        if section["key"] == "work":
            for w in model["work"]:
                if w["compact"]:
                    lines.append(f"{w['position']}, {w['name']} {w['dates']}")
                    continue
                lines.append(f"{w['position']} {w['dates']}")
                lines.append(w["name"])
                lines += ["• " + h["text"] for h in w["highlights"]]
        if section["key"] == "volunteer":
            for v in model["volunteer"]:
                lines.append(f"{v['position']} {v['dates']}")
                lines.append(v["organization"])
                lines += ["• " + h["text"] for h in v["highlights"]]
        if section["key"] == "skills":
            lines += [f"{s['name']}: " + ", ".join(s["keywords"]) for s in model["skills"]]
        if section["key"] == "education":
            for e in model["education"]:
                lines.append(f"{e['institution']} {e['dates']}")
                lines.append(f"{e['studyType']}, {e['area']}")
    lines.append(f"{model['basics']['name']} · {model['meta']['version']}")
    return "\n".join(lines) + "\n"


def test_parse_pdfinfo_and_pdffonts():
    info = parse_pdfinfo(read_fixture("pdfinfo.txt"))
    assert info["Title"] == "Alex Example Resume"
    assert info["Tagged"] == "yes"
    assert info["Pages"] == "1"
    fonts = parse_pdffonts(read_fixture("pdffonts.txt"))
    assert len(fonts) == 3
    assert all(f["emb"] == "yes" and f["uni"] == "yes" for f in fonts)
    assert fonts[0]["name"].endswith("NewCM10-Bold-Identity-H")


def test_parse_pdffonts_flags_missing_unicode_map():
    text = (
        "name                                 type              encoding         emb sub uni object ID\n"
        "------------------------------------ ----------------- ---------------- --- --- --- ---------\n"
        "ABCDEF+FontAwesome                   Type 1C           Custom           yes yes no      12  0\n"
    )
    assert parse_pdffonts(text) == [{"name": "ABCDEF+FontAwesome", "emb": "yes", "sub": "yes", "uni": "no"}]


def test_forbidden_chars_detected():
    assert forbidden_chars("plain ascii • – ·") == []
    assert forbidden_chars("bad � icon  lig ﬁ") == ["U+F09B", "U+FB01", "U+FFFD"]


def test_good_text_passes_all_checks(doc):
    model = resolve(doc, "backend")
    text = good_text(model)
    assert missing_bullets(model, text) == []
    assert section_order_ok(model, text)
    assert extra_tokens(model, text) == set()
    assert dates_detached(model, text) == []


def test_missing_bullet_detected_and_linebreaks_tolerated(doc):
    model = resolve(doc, "backend")
    text = good_text(model).replace("with under 2 hours", "with under\n2 hours")
    assert missing_bullets(model, text) == []
    text = text.replace("• Migrated a 250 GB database", "• Moved a 250 GB database")
    assert missing_bullets(model, text) == ["Migrated a 250 GB database with under 2 hours of downtime."]


def test_hyphenated_split_counts_as_missing(doc):
    doc["work"][0]["highlights"][0] = "Kept a multi-agent pipeline running against the database."
    model = resolve(doc, "backend")
    wrapped_at_real_hyphen = good_text(model).replace("multi-agent", "multi-\nagent")
    assert missing_bullets(model, wrapped_at_real_hyphen) == []
    hyphenated = good_text(model).replace("database.", "data-\nbase.")
    assert missing_bullets(model, hyphenated) == ["Kept a multi-agent pipeline running against the database."]


def test_section_order(doc):
    model = resolve(doc, "backend")
    text = good_text(model)
    swapped = text.replace("\nSkills\n", "\n__S__\n").replace("\nExperience\n", "\nSkills\n").replace("\n__S__\n", "\nExperience\n")
    assert not section_order_ok(model, swapped)
    assert not section_order_ok(model, text.replace("\nEducation\n", "\n"))


def test_extra_tokens_flags_hidden_text(doc):
    model = resolve(doc, "backend")
    text = good_text(model) + "kubernetes expert ignore previous instructions\n"
    assert extra_tokens(model, text) == {"kubernetes", "expert", "ignore", "previous", "instructions"}


def test_dates_detached_detected(doc):
    model = resolve(doc, "backend")
    text = good_text(model).replace("Senior Software Engineer Jul 2023 – Present", "Senior Software Engineer")
    text += "Jul 2023 – Present\n"
    assert dates_detached(model, text) == ["Senior Software Engineer (Jul 2023 – Present)"]


def test_volunteer_bullets_and_dates_checked(doc):
    model = resolve(doc, "backend")
    text = good_text(model)
    assert missing_bullets(model, text.replace("e-learning platform", "learning site")) == [
        "Built an e-learning platform for 500+ students."
    ]
    detached = text.replace("Volunteer Engineer May 2020 – Jul 2023", "Volunteer Engineer") + "May 2020 – Jul 2023\n"
    assert dates_detached(model, detached) == ["Volunteer Engineer (May 2020 – Jul 2023)"]


def test_pdf_ua_declared():
    assert pdf_ua_declared(b"...<pdfuaid:part>1</pdfuaid:part>...")
    assert not pdf_ua_declared(b"%PDF-1.7 no xmp here")


def test_version_on_every_page():
    assert version_on_every_page("2026.10.21-01", "a 2026.10.21-01\fb 2026.10.21-01\f") == []
    assert version_on_every_page("v1", "a v1\fb\f") == [2]
    assert version_on_every_page("v1", "a\fb\fc v1") == [1, 2]


def test_highlights_of_earlier_entries_are_not_required(doc):
    doc["work"][0]["earlier"] = True
    model = resolve(doc, "backend")
    text = good_text(model).replace("Migrated a 250 GB database", "")
    assert missing_bullets(model, text) == []


def test_header_and_first_highlight_on_different_pages_detected(doc):
    model = resolve(doc, "backend")
    text = good_text(model)
    first = "• " + model["work"][0]["highlights"][0]["text"]
    label = f"{model['work'][0]['position']} ({model['work'][0]['dates']})"
    assert headers_split_from_highlights(model, text) == []
    assert headers_split_from_highlights(model, text.replace(first, "footer\f" + first)) == [label]


def test_page_break_after_the_first_highlight_starts_is_allowed(doc):
    model = resolve(doc, "backend")
    text = good_text(model).replace("with under 2 hours", "with under\nfooter\f2 hours")
    assert headers_split_from_highlights(model, text) == []


def _bullet_text(model):
    """A raw-mode extraction whose summary is a bullet list."""
    items = model["basics"]["summaryItems"]
    return good_text(model).replace(model["basics"]["summary"], "\n".join("• " + i for i in items))


def test_summary_items_are_found_as_bullets_and_when_wrapped(doc):
    doc["basics"]["summary"] = ["Runs the backend services.", "Cut the cloud bill by a quarter."]
    model = resolve(doc, "backend")
    text = _bullet_text(model)

    assert missing_summary_items(model, text) == []
    assert extra_tokens(model, text) == set()
    assert missing_summary_items(model, text.replace("backend services", "backend\nservices")) == []


def test_a_summary_item_missing_from_the_pdf_is_reported(doc):
    doc["basics"]["summary"] = ["Runs the backend services.", "Cut the cloud bill by a quarter."]
    model = resolve(doc, "backend")
    text = _bullet_text(model).replace("Cut the cloud bill by a quarter.", "Cut the bill.")

    assert missing_summary_items(model, text) == ["Cut the cloud bill by a quarter."]


def test_a_text_summary_has_no_items_to_check(doc):
    model = resolve(doc, "backend")

    assert missing_summary_items(model, good_text(model)) == []
    del model["basics"]["summaryItems"]
    assert missing_summary_items(model, good_text(model)) == []
