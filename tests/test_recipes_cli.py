"""Recipe validation and complete command-line asset workflows."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml
from PIL import Image

from indie_asset_kit import Recipe, generate, generate_from_recipe, load_recipe
from indie_asset_kit.cli import main


def _recipe_file(tmp_path: Path, suffix: str = ".yaml", **updates: object) -> Path:
    data = {"schema_version": 1, "generator": "spaceship", "seed": 42, **updates}
    path = tmp_path / f"recipe{suffix}"
    text = json.dumps(data) if suffix == ".json" else yaml.safe_dump(data)
    path.write_text(text, encoding="utf-8")
    return path


@pytest.mark.parametrize("suffix", [".yaml", ".yml", ".json"])
def test_load_recipe_resolves_defaults_and_roundtrips(tmp_path: Path, suffix: str) -> None:
    recipe = load_recipe(_recipe_file(tmp_path, suffix))
    data = recipe.to_dict()
    assert data["count"] == 1
    assert data["width"] == data["height"] == 64
    assert data["palette"]["name"] == "retro_space"
    assert data["parameters"]
    assert data["export"] == {
        "spritesheet": False,
        "metadata": True,
        "columns": None,
        "padding": 0,
    }
    assert Recipe.model_validate(json.loads(json.dumps(data))).to_dict() == data


@pytest.mark.parametrize(
    "updates",
    [
        {"schema_version": 2},
        {"schema_version": True},
        {"generator": "missing"},
        {"width": 0},
        {"width": 8},
        {"width": 2049},
        {"height": "64"},
        {"count": True},
        {"count": 129},
        {"width": 2048, "height": 2048, "count": 5},
        {"seed": "42"},
        {"seed": 2**128},
        {"seed": -(2**63) - 1},
        {"palette": "missing"},
        {"parameters": {"missing": True}},
        {"export": {"format": "svg"}},
        {"export": {"output": "../../outside"}},
        {"export": {"spritesheet": "true"}},
        {"export": {"columns": 0}},
        {"export": {"padding": 65}},
        {"output": "../../outside"},
    ],
)
def test_recipe_rejects_invalid_data(updates: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        Recipe.model_validate({"generator": "spaceship", **updates})


def test_recipe_validates_spritesheet_allocation_before_generation() -> None:
    data = {
        "generator": "spaceship",
        "width": 1024,
        "height": 2048,
        "count": 2,
        "export": {"spritesheet": True, "columns": 2},
    }
    assert Recipe.model_validate(data).count == 2
    with pytest.raises(ValueError, match="width"):
        Recipe.model_validate({**data, "width": 2048})
    with pytest.raises(ValueError, match="width"):
        Recipe.model_validate({**data, "export": {**data["export"], "padding": 1}})
    with pytest.raises(ValueError, match="height"):
        Recipe.model_validate({**data, "export": {"spritesheet": True, "columns": 1}})
    # Individual frame export remains valid when no composite image is requested.
    assert Recipe.model_validate({**data, "width": 2048, "export": {}}).count == 2


@pytest.mark.parametrize(
    ("suffix", "content"),
    [
        (".yaml", "generator: spaceship\ngenerator: starfield\n"),
        (".json", '{"generator":"spaceship","seed":1,"seed":2}'),
        (".yaml", "generator: spaceship\nparameters: &p {}\n"),
        (".yaml", "generator: spaceship\nparameters: *missing\n"),
        (".yaml", "!!python/object/apply:os.system ['touch SHOULD_NOT_EXIST']"),
        (".yaml", "generator: [unclosed"),
        (".json", "{broken"),
        (".json", '{"generator":"spaceship","seed":NaN}'),
        (".yaml", "- spaceship\n- starfield\n"),
        (".json", "null"),
        (".yaml", ""),
    ],
)
def test_recipe_parser_rejects_unsafe_or_malformed_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, suffix: str, content: str
) -> None:
    monkeypatch.chdir(tmp_path)
    path = tmp_path / f"recipe{suffix}"
    path.write_text(content, encoding="utf-8")
    with pytest.raises(ValueError):
        load_recipe(path)
    assert not (tmp_path / "SHOULD_NOT_EXIST").exists()


def test_recipe_file_limits_and_encoding(tmp_path: Path) -> None:
    path = tmp_path / "recipe.yaml"
    path.write_bytes(b"#" * (1_048_576 + 1))
    with pytest.raises(ValueError, match="1 MiB"):
        load_recipe(path)
    path.write_bytes(b"\xff\xfe")
    with pytest.raises(ValueError, match="configuration"):
        load_recipe(path)
    path = tmp_path / "recipe.txt"
    path.write_text("generator: spaceship", encoding="utf-8")
    with pytest.raises(ValueError, match=".yaml"):
        load_recipe(path)


def test_custom_palette_recipe_and_seed_override(tmp_path: Path) -> None:
    path = _recipe_file(
        tmp_path,
        ".json",
        palette={"name": "two_colors", "colors": ["#112233", [220, 180, 100, 255]]},
    )
    batch = generate_from_recipe(path, seed=17)
    expected = generate(
        "spaceship",
        seed=17,
        palette={"name": "two_colors", "colors": ["#112233", [220, 180, 100, 255]]},
    )
    assert batch.results[0].seed == 17
    assert batch.results[0].image.tobytes() == expected.image.tobytes()
    assert load_recipe(path).seed == 42
    with pytest.raises(ValueError):
        generate_from_recipe(path, seed=True)


def test_recipe_batch_reproducibility_and_no_implicit_writes(tmp_path: Path) -> None:
    path = _recipe_file(tmp_path, count=3)
    before = set(tmp_path.iterdir())
    first = generate_from_recipe(load_recipe(path))
    second = generate_from_recipe(path)
    assert len(first.results) == 3
    assert [result.image.tobytes() for result in first.results] == [
        result.image.tobytes() for result in second.results
    ]
    assert len({result.image.tobytes() for result in first.results}) == 3
    assert set(tmp_path.iterdir()) == before


@pytest.mark.parametrize("category", ["generators", "palettes"])
def test_cli_discovery_json(category: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert main([category, "list", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data and all("name" in item for item in data)
    identifier = "spaceship" if category == "generators" else "retro_space"
    assert main([category, "info", identifier, "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["name"]
    assert main([category, "list"]) == 0
    assert identifier in capsys.readouterr().out
    assert main([category, "info", "missing"]) == 2
    assert "unknown" in capsys.readouterr().err.lower()


def test_cli_validate_and_init(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = _recipe_file(tmp_path)
    assert main(["recipe", "validate", str(path), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["seed"] == 42
    assert main(["recipe", "validate", str(path)]) == 0
    assert "Valid schema-v1" in capsys.readouterr().out
    assert main(["recipe", "init", "spaceship"]) == 0
    assert yaml.safe_load(capsys.readouterr().out)["generator"] == "spaceship"
    for suffix in (".json", ".yaml"):
        target = tmp_path / f"new{suffix}"
        assert main(["recipe", "init", "spaceship", "--output", str(target)]) == 0
        assert load_recipe(target).generator == "spaceship"
        assert main(["recipe", "init", "spaceship", "--output", str(target)]) == 1
    assert main(["recipe", "init", "spaceship", "--output", str(tmp_path / "bad.txt")]) == 2


def test_cli_generate_exports_resolved_inputs_and_rejects_overwrite(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = _recipe_file(tmp_path, count=2, export={"spritesheet": True, "columns": 2})
    target = tmp_path / "assets"
    command = ["generate", str(path), "--output", str(target), "--seed", "9"]
    assert main(command) == 0
    assert "frame_000.png" in capsys.readouterr().out
    with Image.open(target / "frame_000.png") as frame:
        assert frame.size == (64, 64)
    with Image.open(target / "spritesheet.png") as sheet:
        assert sheet.size == (128, 64)
    assert (target / "metadata.json").is_file()
    assert json.loads((target / "recipe.resolved.json").read_text())["seed"] == 9
    original = (target / "frame_000.png").read_bytes()
    assert main(command) == 1
    assert "error" in capsys.readouterr().err
    assert (target / "frame_000.png").read_bytes() == original
    assert main([*command, "--overwrite"]) == 0


def test_cli_preview_and_error_codes(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = _recipe_file(tmp_path)
    target = tmp_path / "preview"
    assert main(["preview", str(path), "--output", str(target)]) == 0
    assert (target / "spritesheet.png").exists()
    resolved = json.loads((target / "recipe.resolved.json").read_text())
    assert resolved["export"]["spritesheet"] is True
    assert main(["generate", str(tmp_path / "missing.yaml")]) == 1
    assert "error" in capsys.readouterr().err
    path.write_text("generator: missing", encoding="utf-8")
    assert main(["generate", str(path)]) == 2
    assert "unknown generator" in capsys.readouterr().err.lower()


def test_cli_preview_validates_sheet_before_generation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = _recipe_file(tmp_path, width=2048, height=2048, count=2)
    target = tmp_path / "preview"

    def unexpected_generation(*args: object, **kwargs: object) -> None:
        raise AssertionError("invalid preview must not generate source frames")

    monkeypatch.setattr("indie_asset_kit.api.generate_batch", unexpected_generation)
    assert main(["preview", str(path), "--output", str(target)]) == 2
    assert not target.exists()


def test_cli_doctor_and_module_entrypoint(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["doctor", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["offline_generation"] is True
    assert main(["doctor"]) == 0
    assert "python:" in capsys.readouterr().out
    completed = subprocess.run(
        [sys.executable, "-m", "indie_asset_kit", "--version"],
        text=True,
        capture_output=True,
        check=False,
    )
    assert completed.returncode == 0
    assert completed.stdout.strip() == "iak 0.1.0"


def test_cli_parser_help_and_usage(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as help_exit:
        main(["--help"])
    assert help_exit.value.code == 0
    assert "generators" in capsys.readouterr().out
    with pytest.raises(SystemExit) as usage_exit:
        main(["generate"])
    assert usage_exit.value.code == 2
