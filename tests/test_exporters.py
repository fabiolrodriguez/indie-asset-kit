"""Export safety, layout geometry and provenance integration checks."""

import importlib.util
import json
from pathlib import Path

import pytest
from PIL import Image

from indie_asset_kit import BatchResult, Canvas, generate, generate_batch
from indie_asset_kit.exporters import contact_sheet, spritesheet, validate_sheet_layout


def test_single_png_roundtrip_metadata_and_overwrite(tmp_path: Path) -> None:
    result = generate("spaceship", width=32, height=32, seed=11)
    path = tmp_path / "nested" / "ship.png"
    assert result.save(path, metadata=True) == path
    with Image.open(path) as image:
        assert image.mode == "RGBA"
        assert image.tobytes() == result.image.tobytes()
    metadata = json.loads(path.with_suffix(".json").read_text())
    assert metadata["seed"] == 11
    assert metadata["palette"] == result.palette.to_dict()
    assert metadata["parameters"] == result.parameters
    assert metadata["generator_version"]
    assert metadata["environment"]["pillow"]
    original = path.read_bytes()
    with pytest.raises(FileExistsError):
        result.save(path)
    assert path.read_bytes() == original
    result.save(path, metadata=True, overwrite=True)
    with pytest.raises(ValueError, match="png"):
        result.save(tmp_path / "ship.jpg")


def test_preflight_sidecar_before_any_single_write(tmp_path: Path) -> None:
    path = tmp_path / "ship.png"
    path.with_suffix(".json").write_text("existing")
    with pytest.raises(FileExistsError):
        generate("spaceship").save(path, metadata=True)
    assert not path.exists()


@pytest.mark.parametrize("overwrite", ["false", 0, 1, None])
def test_nonboolean_overwrite_never_replaces_existing(tmp_path: Path, overwrite: object) -> None:
    path = tmp_path / "existing.png"
    path.write_bytes(b"original")
    with pytest.raises(ValueError, match="boolean"):
        Canvas(1, 1).save(path, overwrite=overwrite)
    assert path.read_bytes() == b"original"


def test_batch_export_geometry_metadata_and_resolved_recipe(tmp_path: Path) -> None:
    batch = generate_batch("spaceship", width=32, height=32, count=3, seed=23)
    paths = batch.save(
        tmp_path, spritesheet=True, columns=2, padding=2, resolved_recipe={"seed": 23}
    )
    assert {p.name for p in paths} == {
        "frame_000.png",
        "frame_001.png",
        "frame_002.png",
        "spritesheet.png",
        "metadata.json",
        "recipe.resolved.json",
    }
    with Image.open(tmp_path / "spritesheet.png") as sheet:
        assert sheet.size == (66, 66)
        assert sheet.crop((34, 0, 66, 32)).tobytes() == batch.results[1].image.tobytes()
        assert sheet.getpixel((32, 32)) == (0, 0, 0, 0)
    meta = json.loads((tmp_path / "metadata.json").read_text())
    assert meta["root_seed"] == 23
    assert meta["count"] == 3
    assert meta["frames"][1]["rect"] == {"x": 34, "y": 0, "width": 32, "height": 32}
    assert meta["frames"][1]["seed"] == batch.results[1].seed
    assert json.loads((tmp_path / "recipe.resolved.json").read_text()) == {"seed": 23}
    with pytest.raises(FileExistsError):
        batch.save(tmp_path)
    assert len(batch.save(tmp_path, overwrite=True, spritesheet=True)) == 5


def test_sheet_translucent_pixels_are_not_composited_twice() -> None:
    canvas = Canvas(2, 2, (10, 20, 30, 128))
    sheet, frames = spritesheet([canvas.image, canvas.image], columns=2, padding=1)
    assert sheet.pixel(0, 0) == (10, 20, 30, 128)
    assert sheet.pixel(3, 0) == (10, 20, 30, 128)
    assert frames[1]["x"] == 3
    assert contact_sheet([canvas.image], scale=2).image.size == (4, 4)


@pytest.mark.parametrize(
    "count,width,height,columns,padding",
    [
        (0, 32, 32, None, 0),
        (2, 2048, 2048, None, 0),
        (2, 32, 32, 0, 0),
        (2, 32, 32, None, -1),
        (2, 32, 32, None, 65),
    ],
)
def test_sheet_allocation_limits(
    count: int, width: int, height: int, columns: int | None, padding: int
) -> None:
    with pytest.raises(ValueError):
        validate_sheet_layout(count, width, height, columns, padding)


def test_sheet_requires_equal_sized_nonempty_images() -> None:
    with pytest.raises(ValueError, match="at least"):
        spritesheet([])
    with pytest.raises(ValueError, match="matching"):
        spritesheet([Image.new("RGBA", (1, 1)), Image.new("RGBA", (2, 1))])


def test_batch_checks_all_targets_before_any_write(tmp_path: Path) -> None:
    (tmp_path / "frame_001.png").write_bytes(b"existing")
    batch = generate_batch("spaceship", count=2)
    with pytest.raises(FileExistsError):
        batch.save(tmp_path)
    assert not (tmp_path / "frame_000.png").exists()
    assert (tmp_path / "frame_001.png").read_bytes() == b"existing"


def test_batch_checks_all_mutable_frame_dimensions_before_write(tmp_path: Path) -> None:
    first = generate("starfield", width=1, height=1)
    last = generate("starfield", width=1, height=1)
    last.canvas.image = Image.new("RGBA", (2049, 1))
    with pytest.raises(ValueError):
        BatchResult((first, last)).save(tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_batch_avoids_partial_output_on_bad_config(tmp_path: Path) -> None:
    batch = generate_batch("spaceship", count=1)
    for options in (
        {"spritesheet": "false"},
        {"metadata": 1},
        {"overwrite": "false"},
        {"padding": -1},
    ):
        with pytest.raises(ValueError):
            batch.save(tmp_path, **options)
    assert list(tmp_path.iterdir()) == []


def test_symlink_target_is_never_followed(tmp_path: Path) -> None:
    target = tmp_path / "protected.png"
    target.write_bytes(b"protected")
    link = tmp_path / "linked.png"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation unavailable for this account")
    with pytest.raises(FileExistsError, match="symlink"):
        Canvas(1, 1).save(link, overwrite=True)
    assert target.read_bytes() == b"protected"
    directory = tmp_path / "linked-dir"
    directory.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(FileExistsError, match="symlink"):
        generate_batch("spaceship").save(directory, overwrite=True)


def test_output_directory_and_empty_batch_errors(tmp_path: Path) -> None:
    with pytest.raises(ValueError):
        BatchResult(()).save(tmp_path)
    file = tmp_path / "file"
    file.write_text("x")
    with pytest.raises(NotADirectoryError):
        generate_batch("spaceship").save(file)


def test_gallery_script_reproduces_all_previews(tmp_path: Path) -> None:
    script = Path(__file__).resolve().parents[1] / "scripts" / "generate_gallery.py"
    spec = importlib.util.spec_from_file_location("gallery", script)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    paths = module.build_gallery(tmp_path)
    assert len(paths) == 7
    first = {path.name: path.read_bytes() for path in paths}
    module.build_gallery(tmp_path)
    assert first == {path.name: path.read_bytes() for path in paths}
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert set(manifest) == {"spaceship", "texture", "circuit", "starfield", "ui_panel"}
    with Image.open(tmp_path / "overview.png") as overview:
        assert overview.size == (1120, 1040)
