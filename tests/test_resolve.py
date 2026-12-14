import json

import pytest
import yaml

import resolve


@pytest.fixture
def source(tmp_path, doc):
    path = tmp_path / "cv.yaml"
    path.write_text(yaml.safe_dump(doc), encoding="utf-8")
    return path


def test_writes_json_that_ends_with_a_newline(source, tmp_path):
    out = tmp_path / "resolved.json"

    assert resolve.main([str(source), "--variant", "backend", "--out", str(out)]) == 0

    text = out.read_text(encoding="utf-8")
    assert text.endswith("\n")
    assert json.loads(text)["basics"]["name"] == "Alex Example"


def test_creates_the_output_directory(source, tmp_path):
    out = tmp_path / "missing" / "nested" / "resolved.json"

    assert resolve.main([str(source), "--variant", "backend", "--out", str(out)]) == 0

    assert out.is_file()


def test_unknown_variant_fails_with_a_message(source, tmp_path, capsys):
    out = tmp_path / "resolved.json"

    assert resolve.main([str(source), "--variant", "nope", "--out", str(out)]) == 1

    assert capsys.readouterr().err.startswith("resolve:")
    assert not out.exists()
