import pytest

from cvlib import CVError, load_cv, resolve, validate_cv


def test_base_doc_is_valid(doc, schema_path):
    validate_cv(doc, schema_path)


def test_variant_scalar_uses_override_then_default(doc, schema_path):
    validate_cv(doc, schema_path)
    assert resolve(doc, "ai")["basics"]["label"] == "Backend Engineer moving into AI engineering"
    assert resolve(doc, "backend")["basics"]["label"] == "Senior Backend Engineer"


def test_untagged_bullet_in_all_variants_tagged_only_in_listed(doc):
    backend = [h["text"] for h in resolve(doc, "backend")["work"][0]["highlights"]]
    ai = [h["text"] for h in resolve(doc, "ai")["work"][0]["highlights"]]
    assert backend == ["Migrated a 250 GB database with under 2 hours of downtime."]
    assert ai == [
        "Migrated a 250 GB database with under 2 hours of downtime.",
        "Wrote agent skills for release runbooks.",
    ]


def test_tagged_work_entry_and_skill_group_filtered(doc):
    ai = resolve(doc, "ai")
    assert [w["name"] for w in ai["work"]] == ["Acme Corp"]
    assert [s["name"] for s in ai["skills"]] == ["Backend", "AI tooling"]
    backend = resolve(doc, "backend")
    assert [w["name"] for w in backend["work"]] == ["Acme Corp", "Old Co"]
    assert [s["name"] for s in backend["skills"]] == ["Backend"]


def test_unknown_tag_raises_with_path(doc, schema_path):
    doc["work"][0]["highlights"][1]["tags"] = ["fd"]
    with pytest.raises(CVError) as err:
        validate_cv(doc, schema_path)
    assert "fd" in str(err.value)
    assert "work[0].highlights[1]" in str(err.value)


def test_unknown_variant_key_raises(doc, schema_path):
    doc["basics"]["label"] = {"default": "A", "aii": "B"}
    with pytest.raises(CVError) as err:
        validate_cv(doc, schema_path)
    assert "aii" in str(err.value)


def test_unknown_variant_requested_raises(doc):
    with pytest.raises(CVError):
        resolve(doc, "fde")


def test_yaml_date_normalized(tmp_path):
    path = tmp_path / "cv.yaml"
    path.write_text("work:\n  - startDate: 2023-07-01\n    endDate: 2024-05-31T10:00:00\n")
    loaded = load_cv(str(path))
    assert loaded["work"][0]["startDate"] == "2023-07-01"
    assert loaded["work"][0]["endDate"].startswith("2024-05-31")


def test_boolean_where_text_expected_rejected(doc, schema_path, tmp_path):
    path = tmp_path / "cv.yaml"
    path.write_text("countryCode: NO\n")
    doc["basics"]["location"]["countryCode"] = load_cv(str(path))["countryCode"]
    with pytest.raises(CVError) as err:
        validate_cv(doc, schema_path)
    assert "basics.location.countryCode" in str(err.value)


@pytest.mark.parametrize("where", ["phone", "address"])
def test_phone_or_address_in_cv_yaml_rejected(doc, schema_path, where):
    if where == "phone":
        doc["basics"]["phone"] = "+1 555 010 0000"
    else:
        doc["basics"]["location"]["address"] = "1 Main St"
    with pytest.raises(CVError) as err:
        validate_cv(doc, schema_path)
    assert where in str(err.value)


def test_compact_entry_cannot_carry_bullets(doc, schema_path):
    doc["work"][1]["highlights"] = ["Something that would be silently dropped."]
    with pytest.raises(CVError):
        validate_cv(doc, schema_path)


def test_dates_display(doc):
    model = resolve(doc, "backend")
    assert model["work"][0]["dates"] == "Jul 2023 – Present"
    assert model["work"][1]["dates"] == "2013 – 2022"
    assert model["education"][0]["dates"] == "2008 – 2011"
    doc["work"][0]["startDate"] = "2022-03-15"
    doc["work"][0]["endDate"] = "2023-01"
    assert resolve(doc, "backend")["work"][0]["dates"] == "Mar 2022 – Jan 2023"


def test_sections_follow_variant_order(doc):
    assert [s["key"] for s in resolve(doc, "ai")["sections"]] == ["summary", "work", "skills", "education"]
    assert [s["title"] for s in resolve(doc, "backend")["sections"]] == ["Summary", "Skills", "Experience", "Volunteer", "Education"]


def test_volunteer_resolved_and_filtered(doc):
    backend = resolve(doc, "backend")["volunteer"]
    assert [v["organization"] for v in backend] == ["Community Group"]
    assert backend[0]["dates"] == "May 2020 – Jul 2023"
    assert backend[0]["highlights"] == [{"text": "Built an e-learning platform for 500+ students.", "status": None}]
    assert [v["organization"] for v in resolve(doc, "ai")["volunteer"]] == ["Community Group", "Talk Club"]


def test_verify_count_includes_volunteer(doc):
    doc["volunteer"][0]["highlights"] = [{"text": "Served 500+ students.", "status": "verify"}]
    assert resolve(doc, "backend")["meta"]["verify_count"] == 1


def test_empty_section_is_dropped(doc):
    doc["meta"]["variants"]["ai"]["sections"].append("projects")
    assert "projects" not in [s["key"] for s in resolve(doc, "ai")["sections"]]


def test_verify_count_and_status_kept(doc):
    model = resolve(doc, "ai")
    assert model["meta"]["verify_count"] == 1
    assert model["work"][0]["highlights"][1]["status"] == "verify"
    assert resolve(doc, "backend")["meta"]["verify_count"] == 0


def test_text_whitespace_collapsed(doc):
    doc["basics"]["summary"] = "Line one\nline two.  \n"
    assert resolve(doc, "backend")["basics"]["summary"] == "Line one line two."


def test_dates_and_location_can_differ_per_variant(doc, schema_path):
    doc["meta"]["variants"]["linkedin"] = {"sections": ["work"]}
    doc["work"][0]["startDate"] = {"default": "2023-07", "linkedin": "2024-06"}
    doc["work"][0]["location"] = {"default": "Remote, U.S. company", "linkedin": "United States"}
    validate_cv(doc, schema_path)
    li = resolve(doc, "linkedin")["work"][0]
    assert (li["startDate"], li["dates"], li["location"]) == ("2024-06", "Jun 2024 – Present", "United States")
    be = resolve(doc, "backend")["work"][0]
    assert (be["startDate"], be["dates"], be["location"]) == ("2023-07", "Jul 2023 – Present", "Remote, U.S. company")


def test_per_variant_date_still_checked(doc, schema_path):
    doc["work"][0]["startDate"] = {"default": "July 2023"}
    with pytest.raises(CVError):
        validate_cv(doc, schema_path)


def test_employment_type_passed_through(doc, schema_path):
    doc["work"][0]["employmentType"] = "Full-time"
    validate_cv(doc, schema_path)
    assert resolve(doc, "backend")["work"][0]["employmentType"] == "Full-time"


def test_paragraph_breaks_are_kept(doc):
    doc["basics"]["summary"] = "First paragraph\nstill first.\n\n  Second   paragraph.\n"
    assert resolve(doc, "backend")["basics"]["summary"] == "First paragraph still first.\n\nSecond paragraph."


def test_private_merge_only_when_given(doc):
    assert "phone" not in resolve(doc, "backend")["basics"]
    model = resolve(doc, "backend", private={"phone": "+1 555 010 0000", "email": "alex.private@example.com"})
    assert model["basics"]["phone"] == "+1 555 010 0000"
    assert model["basics"]["email"] == "alex.private@example.com"


def test_private_file_with_unknown_key_rejected(doc):
    with pytest.raises(CVError):
        resolve(doc, "backend", private={"address": "1 Main St"})


def test_meta_title_and_version(doc):
    meta = resolve(doc, "backend", version="2026.10.14-01")["meta"]
    assert meta["title"] == "Alex Example Resume"
    assert meta["version"] == "2026.10.14-01"
    assert meta["max_pages"] == 2


def test_pending_verify_finds_entries_outside_pdf_variants(doc):
    from cvlib import pending_verify

    assert pending_verify(doc) == ["work[0].highlights[1]"]
    doc["work"][0]["highlights"] = [{"text": "Profile-only claim.", "tags": ["linkedin"], "status": "verify"}]
    assert pending_verify(doc) == ["work[0].highlights[0]"]


def test_pending_verify_empty_when_all_confirmed(doc):
    from cvlib import pending_verify

    doc["work"][0]["highlights"][1].pop("status")
    assert pending_verify(doc) == []


def _earlier_entry(name, start, end, **extra):
    return {"name": name, "position": "Developer", "startDate": start, "endDate": end, "earlier": True, **extra}


def test_schema_accepts_boolean_earlier_only(doc, schema_path):
    doc["work"][1]["earlier"] = True
    validate_cv(doc, schema_path)
    doc["work"][1]["earlier"] = "yes"
    with pytest.raises(CVError) as err:
        validate_cv(doc, schema_path)
    assert "work[1].earlier" in str(err.value)


def test_earlier_flag_and_span_follow_the_variant(doc):
    doc["work"] += [
        _earlier_entry("First Shop", "2009-02", "2010-06"),
        _earlier_entry("Second Shop", "2010-07", "2012-11", tags=["backend"]),
    ]
    backend = resolve(doc, "backend")
    assert [w["earlier"] for w in backend["work"]] == [False, False, True, True]
    assert backend["earlier"] == {"title": "Earlier experience", "dates": "Feb 2009 – Nov 2012"}
    assert resolve(doc, "ai")["earlier"] is None  # one earlier entry: no block title
    assert [w["earlier"] for w in resolve(doc, "ai")["work"]] == [False, True]


def test_earlier_block_needs_two_entries_in_the_variant(doc):
    doc["work"] += [
        _earlier_entry("First Shop", "2009-02", "2010-06"),
        _earlier_entry("Second Shop", "2010-07", "2012-11", tags=["backend"]),
    ]
    assert resolve(doc, "ai")["earlier"] is None
    assert resolve(doc, "backend")["earlier"] == {"title": "Earlier experience", "dates": "Feb 2009 – Nov 2012"}


def test_no_earlier_block_without_earlier_entries(doc):
    assert resolve(doc, "backend")["earlier"] is None


def test_keyline_resolved_per_variant_and_omitted_when_absent(doc):
    assert "keyline" not in resolve(doc, "backend")["basics"]
    doc["basics"]["keyline"] = {"default": "Alpha, Beta", "ai": "Gamma, Delta"}
    assert resolve(doc, "backend")["basics"]["keyline"] == "Alpha, Beta"
    assert resolve(doc, "ai")["basics"]["keyline"] == "Gamma, Delta"


def test_schema_accepts_keyline(doc, schema_path):
    doc["basics"]["keyline"] = "Alpha, Beta"
    validate_cv(doc, schema_path)


def test_array_summary_gives_summary_items_and_a_joined_summary(doc, schema_path):
    doc["basics"]["summary"] = {
        "default": ["First point.", "  Second\n point.  ", "Third point."],
        "ai": "A single paragraph.",
    }
    validate_cv(doc, schema_path)

    backend = resolve(doc, "backend")["basics"]

    assert backend["summaryItems"] == ["First point.", "Second point.", "Third point."]
    assert backend["summary"] == "First point. Second point. Third point."


def test_string_summary_has_no_summary_items(doc):
    assert resolve(doc, "backend")["basics"]["summaryItems"] is None

    doc["basics"]["summary"] = {"default": ["One.", "Two."], "ai": "A single paragraph."}

    ai = resolve(doc, "ai")["basics"]
    assert (ai["summary"], ai["summaryItems"]) == ("A single paragraph.", None)


def test_summary_items_is_none_without_a_summary(doc):
    del doc["basics"]["summary"]

    basics = resolve(doc, "backend")["basics"]

    assert "summary" not in basics
    assert basics["summaryItems"] is None


def test_a_top_level_array_summary_applies_to_every_variant(doc, schema_path):
    doc["basics"]["summary"] = ["Only point."]
    validate_cv(doc, schema_path)

    assert resolve(doc, "ai")["basics"]["summaryItems"] == ["Only point."]


@pytest.mark.parametrize("items", [[], ["x"] * 6, [""], ["ok", 3]])
def test_summary_array_needs_one_to_five_non_empty_strings(doc, schema_path, items):
    doc["basics"]["summary"] = {"default": items}
    with pytest.raises(CVError):
        validate_cv(doc, schema_path)


def test_five_summary_items_are_accepted(doc, schema_path):
    doc["basics"]["summary"] = {"default": ["x"] * 5}
    validate_cv(doc, schema_path)


@pytest.mark.parametrize("where", ["label", "keyline"])
def test_other_basics_fields_do_not_accept_an_array(doc, schema_path, where):
    doc["basics"][where] = {"default": ["one", "two"]}
    with pytest.raises(CVError):
        validate_cv(doc, schema_path)


def test_entry_summary_does_not_accept_an_array(doc, schema_path):
    doc["work"][0]["summary"] = ["one", "two"]
    with pytest.raises(CVError):
        validate_cv(doc, schema_path)
