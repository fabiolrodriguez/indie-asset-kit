"""Behavioral tests for deterministic state, composition, colors and effects."""

import json
import random
from pathlib import Path

import pytest
from PIL import Image

from indie_asset_kit import Canvas, Palette, generate, generate_batch, get_palette, load_palette
from indie_asset_kit.core import create_rng, derive_seed
from indie_asset_kit.effects import glow, mirror, outline, palette_map, pixel_scale, replace_color
from indie_asset_kit.palettes import parse_color
from indie_asset_kit.primitives import (
    ellipse,
    gradient,
    grid,
    line,
    mask,
    noise,
    periodic_noise,
    polygon,
    rectangle,
)


def test_seed_derivation_is_stable_and_does_not_touch_global_rng() -> None:
    before = random.getstate()
    assert derive_seed(42, "layer") == derive_seed(42, "layer")
    assert derive_seed(42, "layer") != derive_seed(42, "other")
    assert derive_seed(-42, "layer") != derive_seed(42, "layer")
    assert create_rng(42).random() == create_rng(42).random()
    generate("spaceship", seed=42)
    assert random.getstate() == before
    for seed in (True, "42", 1.5, 2**128, -(2**63) - 1):
        with pytest.raises(ValueError):
            create_rng(seed)
    with pytest.raises(ValueError):
        derive_seed(42, "")


@pytest.mark.parametrize(
    "color, expected",
    [
        ("#Aa00ff", (170, 0, 255, 255)),
        ("#12345678", (18, 52, 86, 120)),
        ([1, 2, 3], (1, 2, 3, 255)),
        ((1, 2, 3, 4), (1, 2, 3, 4)),
    ],
)
def test_colors(color: object, expected: tuple[int, ...]) -> None:
    assert parse_color(color) == expected


@pytest.mark.parametrize(
    "color",
    ["red", "#fff", "#GG0000", "# F0000", "#+F0000", [True, 0, 0], [256, 0, 0], [0, 0], 1, None],
)
def test_invalid_colors(color: object) -> None:
    with pytest.raises(ValueError):
        parse_color(color)


def test_palette_roundtrip_roles_and_immutability(tmp_path: Path) -> None:
    palette = Palette("custom", ["#102030", [5, 6, 7, 8]], {"accent": "#AABBCC"})
    assert palette.color("missing", 3) == (5, 6, 7, 8)
    assert palette.color("accent") == (170, 187, 204, 255)
    assert get_palette(palette) is palette
    assert get_palette(palette.to_dict()).to_dict() == palette.to_dict()
    with pytest.raises(TypeError):
        palette.roles["accent"] = (0, 0, 0, 0)
    path = tmp_path / "palette.json"
    path.write_text(json.dumps(palette.to_dict()))
    assert load_palette(path).to_dict() == palette.to_dict()


@pytest.mark.parametrize(
    "data",
    [
        {"name": "bad", "colors": []},
        {"colors": ["#000000"], "file": "foo"},
        {},
        42,
        {"name": "", "colors": ["#000000"]},
        {"colors": ["#000000"], "roles": []},
        {"colors": ["#000000"], "roles": {1: "#000000"}},
    ],
)
def test_invalid_palette(data: object) -> None:
    with pytest.raises(ValueError):
        get_palette(data)


def test_canvas_rgba_copy_composition_and_pixel_boundaries() -> None:
    base = Canvas(4, 4, "#000000")
    assert base.pixel(0, 0) == (0, 0, 0, 255)
    assert base.pixel(0, 0, "#11223344") == (17, 34, 51, 68)
    copy = base.copy()
    copy.pixel(0, 0, "#FFFFFF")
    assert base.pixel(0, 0) != copy.pixel(0, 0)
    base.compose(Canvas(2, 2, (255, 0, 0, 128)), 1, 1)
    assert base.pixel(1, 1) == (128, 0, 0, 255)
    assert base.pixel(3, 3) == (0, 0, 0, 255)
    base.compose(Canvas(2, 2, "#FFFFFF"), -1, -1)
    assert base.pixel(0, 0) == (255, 255, 255, 255)
    for x, y in ((-1, 0), (4, 0), (0, 4), (0, True)):
        with pytest.raises(ValueError):
            base.pixel(x, y)
    source = Image.new("RGB", (1, 1), "white")
    assert Canvas.from_image(source).image.mode == "RGBA"


@pytest.mark.parametrize("width,height", [(0, 1), (1, 0), (2049, 1), (True, 1), (1.2, 1)])
def test_allocation_limits(width: int, height: int) -> None:
    with pytest.raises(ValueError):
        Canvas(width, height)


def test_primitives_gradient_noise_and_masks() -> None:
    canvas = Canvas(16, 16)
    line(canvas, (0, 0), (15, 0), "#FF0000")
    rectangle(canvas, (2, 2, 5, 5), "#00FF00", outline="#FFFFFF")
    ellipse(canvas, (6, 6, 10, 10), "#0000FF")
    polygon(canvas, [(0, 15), (2, 12), (4, 15)], "#FFFFFF")
    assert canvas.pixel(0, 0) == (255, 0, 0, 255)
    assert canvas.pixel(3, 3) == (0, 255, 0, 255)
    assert canvas.pixel(8, 8) == (0, 0, 255, 255)
    grid(canvas, spacing=8, color="#123456")
    assert canvas.pixel(8, 0) == (18, 52, 86, 255)
    for vertical in (True, False):
        ramp = gradient(3, 3, "#00000000", "#FFFFFF", vertical=vertical)
        assert ramp.pixel(0, 0) == (0, 0, 0, 0)
        assert ramp.pixel(2, 2) == (255, 255, 255, 255)
        assert ramp.pixel(1, 1) == (128, 128, 128, 128)
    assert gradient(1, 1, "#000000", "#FFFFFF").pixel(0, 0) == (0, 0, 0, 255)
    assert noise(16, 16, seed=5).image.tobytes() == noise(16, 16, seed=5).image.tobytes()
    assert noise(16, 16, seed=5).image.tobytes() != noise(16, 16, seed=6).image.tobytes()
    assert mask(canvas, Image.new("L", (16, 16), 0)).image.getbbox() is None
    with pytest.raises(ValueError):
        mask(canvas, Image.new("L", (1, 1)))
    with pytest.raises(ValueError):
        polygon(canvas, [(0, 0), (1, 1)], "#FFFFFF")


def test_periodic_noise_edges_and_seed_variation() -> None:
    image = periodic_noise(17, 13, seed=1)
    assert image.crop((0, 0, 1, 13)).tobytes() == image.crop((16, 0, 17, 13)).tobytes()
    assert image.crop((0, 0, 17, 1)).tobytes() == image.crop((0, 12, 17, 13)).tobytes()
    assert image.tobytes() != periodic_noise(17, 13, seed=2).tobytes()


def test_effects_preserve_input_and_expected_pixels() -> None:
    canvas = Canvas(5, 5)
    canvas.pixel(2, 2, "#FF0000")
    before = canvas.image.tobytes()
    edged = outline(canvas, "#00FF00")
    assert edged.pixel(1, 2) == (0, 255, 0, 255)
    assert edged.pixel(2, 2) == (255, 0, 0, 255)
    assert edged.pixel(0, 0)[3] == 0  # Hidden RGB is unspecified for transparent pixels.
    assert pixel_scale(canvas, 2).image.size == (10, 10)
    assert replace_color(canvas, "#FF0000", "#0000FF").pixel(2, 2) == (0, 0, 255, 255)
    assert replace_color(canvas, "#FFFFFF", "#0000FF").image.tobytes() == before
    canvas.pixel(0, 1, "#FFFFFF")
    assert mirror(canvas).pixel(4, 1) == (255, 255, 255, 255)
    assert mirror(canvas, horizontal=False).pixel(0, 3) == (255, 255, 255, 255)
    canvas.pixel(0, 1, (0, 0, 0, 0))
    mapped = palette_map(canvas, Palette("alpha", ["#00FF0080"]))
    assert mapped.pixel(2, 2) == (0, 255, 0, 128)
    assert mapped.pixel(0, 0)[3] == 0
    assert glow(canvas).pixel(1, 2)[3] > 0
    assert canvas.image.tobytes() == before


@pytest.mark.parametrize(
    "effect,kwargs",
    [
        (outline, {"width": 0}),
        (pixel_scale, {"factor": 0}),
        (pixel_scale, {"factor": True}),
        (glow, {"radius": float("nan")}),
        (glow, {"radius": 33}),
        (mirror, {"horizontal": 1}),
    ],
)
def test_invalid_effect_inputs(effect: object, kwargs: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        effect(Canvas(2, 2), **kwargs)


def test_batch_seeds_and_incremental_count() -> None:
    small = generate_batch("spaceship", count=2, seed=42)
    big = generate_batch("spaceship", count=3, seed=42)
    assert small.results[0].seed == 42
    assert small.results[1].seed == derive_seed(42, "frame:1")
    assert all(
        a.image.tobytes() == b.image.tobytes()
        for a, b in zip(small.results, big.results, strict=False)
    )
    assert small.results[0].image.tobytes() == generate("spaceship", seed=42).image.tobytes()
    with pytest.raises(ValueError, match="total pixels"):
        generate_batch("spaceship", width=2048, height=2048, count=5)
