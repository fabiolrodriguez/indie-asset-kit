"""Bounded parsing protects recipe and palette loaders before schema validation."""

from pathlib import Path

import pytest

from indie_asset_kit._data import load_mapping


@pytest.mark.parametrize(
    "filename,content",
    [
        ("a.json", '{"a":NaN}'),
        ("a.json", '{"a":Infinity}'),
        ("a.json", '{"a":1,"a":2}'),
        ("a.json", '{"a":'),
        ("a.yaml", "a: 1\na: 2"),
        ("a.yaml", "1: value"),
        ("a.yaml", "x: &x [0]\ny: *x"),
        ("a.yaml", "x: !!python/object/apply:os.system ['pwd']"),
        ("a.yaml", "[1,2]"),
        ("a.json", "null"),
        ("a.txt", "{}"),
        ("a.yaml", "x: ["),
        ("a.json", '{"x":' + "[" * 40 + "0" + "]" * 40 + "}"),
        ("a.yaml", "x: " + "[" * 40 + "0" + "]" * 40),
        ("a.json", '{"x":[' + ",".join(["0"] * 16_384) + "]}"),
        ("a.yaml", "x: [" + ",".join(["0"] * 16_384) + "]"),
    ],
)
def test_invalid_or_oversized_structure(tmp_path: Path, filename: str, content: str) -> None:
    path = tmp_path / filename
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        load_mapping(path)


def test_input_size_and_utf8_errors(tmp_path: Path) -> None:
    path = tmp_path / "a.json"
    path.write_bytes(b" " * 1_048_577)
    with pytest.raises(ValueError, match="1 MiB"):
        load_mapping(path)
    path.write_bytes(b"\xff")
    with pytest.raises(ValueError, match="invalid configuration"):
        load_mapping(path)


def test_nested_mapping_and_sequence_are_loaded_without_coercion(tmp_path: Path) -> None:
    path = tmp_path / "a.yml"
    path.write_text("x:\n  - a: 1\n    b: [true, 1.5, null]\n")
    assert load_mapping(path) == {"x": [{"a": 1, "b": [True, 1.5, None]}]}
