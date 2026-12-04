"""Procedural invariants and public generator contract tests."""

from __future__ import annotations

import json
import random

import pytest
from PIL import Image, ImageOps
from pydantic import ValidationError

from indie_asset_kit import generate, generate_batch, get_generator, list_generators
from indie_asset_kit.palettes import Palette

IDS = ["spaceship", "texture", "circuit", "starfield", "ui_panel"]


def _pixels(image: Image.Image) -> list[tuple[int, ...]]:
    data = image.tobytes()
    return [tuple(data[index : index + 4]) for index in range(0, len(data), 4)]


@pytest.mark.parametrize("identifier", IDS)
def test_public_generation_is_reproducible_and_varied(identifier: str) -> None:
    first = generate(identifier, width=48, height=32, seed=42)
    second = generate(identifier, width=48, height=32, seed=42)
    assert first.image.mode == "RGBA"
    assert first.image.size == (48, 32)
    assert first.image.tobytes() == second.image.tobytes()
    samples = {
        generate(identifier, width=48, height=32, seed=seed).image.tobytes() for seed in range(5)
    }
    assert len(samples) > 1


@pytest.mark.parametrize("identifier", IDS)
def test_generation_does_not_mutate_global_random_state(identifier: str) -> None:
    state = random.getstate()
    generate(identifier, seed=91)
    assert random.getstate() == state


@pytest.mark.parametrize("identifier", IDS)
def test_one_color_custom_palette_is_supported(identifier: str) -> None:
    custom = Palette("cyan", ["#00FFFF"])
    result = generate(identifier, seed=7, palette=custom)
    assert result.palette.name == "cyan"
    assert all(pixel[0] == 0 for pixel in _pixels(result.image))
    assert any(pixel[1] > 0 and pixel[3] > 0 for pixel in _pixels(result.image))


@pytest.mark.parametrize("identifier", IDS)
def test_registry_introspection_matches_strict_parameters(identifier: str) -> None:
    definition = get_generator(identifier)
    data = definition.to_dict()
    assert data["id"] == identifier
    assert data["version"]
    assert data["parameters"]["additionalProperties"] is False
    assert data["defaults"] == definition.parameters().model_dump(mode="json")
    assert json.loads(json.dumps(data)) == data
    with pytest.raises(ValidationError):
        definition.parameters.model_validate({"unsupported": 1})
    with pytest.raises(ValueError, match="unsupported"):
        generate(identifier, unsupported=1)


def test_registry_is_explicit_and_unknown_ids_are_actionable() -> None:
    assert [item.id for item in list_generators()] == IDS
    with pytest.raises(ValueError, match="choose from"):
        get_generator("../../module")
    with pytest.raises(ValueError):
        get_generator(None)  # type: ignore[arg-type]


@pytest.mark.parametrize("identifier", [[], {}, 4, True, ["spaceship"]])
def test_registry_rejects_non_string_ids_with_value_error(identifier: object) -> None:
    with pytest.raises(ValueError, match="Unknown generator"):
        get_generator(identifier)  # type: ignore[arg-type]


@pytest.mark.parametrize("width", [16, 31, 32, 63])
def test_spaceship_is_exactly_mirrored_with_transparent_margin(width: int) -> None:
    image = generate("spaceship", width=width, height=40, seed=4281).image
    assert image.tobytes() == ImageOps.mirror(image).tobytes()
    assert image.getpixel((0, 0))[3] == 0
    assert image.getbbox() is not None
    assert image.getextrema()[3] == (0, 255)


def test_spaceship_controls_remove_outline_and_flame() -> None:
    bare = generate("spaceship", seed=4, outline=False, engine_glow=False, complexity=0.0)
    detailed = generate("spaceship", seed=4, outline=True, engine_glow=True, complexity=1.0)
    assert bare.image.tobytes() != detailed.image.tobytes()
    assert bare.image.getbbox()[3] < detailed.image.getbbox()[3]


@pytest.mark.parametrize("pattern", ["noise", "checker"])
@pytest.mark.parametrize("size", [(2, 2), (17, 31), (64, 48)])
def test_texture_opposite_edges_are_identical(pattern: str, size: tuple[int, int]) -> None:
    width, height = size
    image = generate(
        "texture", width=width, height=height, seed=987, pattern=pattern, scale=7, octaves=4
    ).image
    assert [image.getpixel((0, y)) for y in range(height)] == [
        image.getpixel((width - 1, y)) for y in range(height)
    ]
    assert [image.getpixel((x, 0)) for x in range(width)] == [
        image.getpixel((x, height - 1)) for x in range(width)
    ]


def test_texture_is_palette_mapped_and_contrast_is_effective() -> None:
    low = generate("texture", seed=49, contrast=0.1)
    high = generate("texture", seed=49, contrast=4.0)
    assert set(_pixels(high.image)) <= set(high.palette.colors)
    assert len(set(_pixels(low.image))) < len(set(_pixels(high.image)))


def test_circuit_density_controls_geometric_content() -> None:
    empty = generate("circuit", seed=12, density=0.0)
    busy = generate("circuit", seed=12, density=1.0, trace_width=3)
    assert len(set(_pixels(empty.image))) == 1
    assert len(set(_pixels(busy.image))) >= 4
    assert empty.image.getpixel((0, 0)) == busy.image.getpixel((0, 0))
    # All board pixels remain opaque with the built-in palette.
    assert busy.image.getextrema()[3] == (255, 255)


def test_circuit_pitch_larger_than_image_is_safe() -> None:
    result = generate("circuit", width=16, height=16, grid=64, density=1.0)
    assert result.image.size == (16, 16)


@pytest.mark.parametrize("seed", [0, 42, 2718])
def test_circuit_local_routes_preserve_readable_negative_space(seed: int) -> None:
    result = generate("circuit", width=256, height=192, density=0.65, seed=seed)
    background = result.palette.color("background")
    pixels = _pixels(result.image)
    assert pixels.count(background) > len(pixels) * 2 / 3


def test_starfield_density_and_layer_controls() -> None:
    empty = generate("starfield", density=0.0)
    stars = generate("starfield", density=0.05, layers=5, glow=True, seed=17)
    sharp = generate("starfield", density=0.05, layers=5, glow=False, seed=17)
    assert len(set(_pixels(empty.image))) == 1
    assert stars.image.tobytes() != sharp.image.tobytes()
    assert len(set(_pixels(stars.image))) > 4
    assert generate("starfield", width=1, height=1).image.size == (1, 1)


def test_panel_transparency_inset_and_rivets() -> None:
    result = generate("ui_panel", width=64, height=32, seed=7)
    assert result.image.getpixel((0, 0))[3] == 0
    assert result.image.getpixel((32, 16)) == result.palette.color("background")
    no_rivets = generate("ui_panel", width=64, height=32, seed=7, rivets=False)
    assert result.image.tobytes() != no_rivets.image.tobytes()
    square = generate("ui_panel", width=32, height=32, corner_radius=0)
    assert square.image.getpixel((0, 0))[3] == 255


@pytest.mark.parametrize(
    "identifier,params",
    [
        ("spaceship", {"complexity": -0.1}),
        ("spaceship", {"outline": "false"}),
        ("spaceship", {"complexity": float("nan")}),
        ("texture", {"scale": True}),
        ("texture", {"scale": 33}),
        ("texture", {"octaves": 0}),
        ("texture", {"contrast": float("inf")}),
        ("texture", {"pattern": "unknown"}),
        ("circuit", {"density": 1.1}),
        ("circuit", {"grid": 3}),
        ("circuit", {"trace_width": 4}),
        ("starfield", {"density": -0.1}),
        ("starfield", {"layers": 6}),
        ("starfield", {"glow": 1}),
        ("ui_panel", {"border": 0}),
        ("ui_panel", {"inset": "5"}),
        ("ui_panel", {"corner_radius": 33}),
    ],
)
def test_invalid_parameter_boundaries(identifier: str, params: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        generate(identifier, **params)


@pytest.mark.parametrize("identifier", ["spaceship", "circuit", "ui_panel", "texture"])
def test_generator_minimum_dimensions_are_enforced(identifier: str) -> None:
    definition = get_generator(identifier)
    with pytest.raises(ValueError, match="requires"):
        generate(identifier, width=definition.minimum_size - 1)
    with pytest.raises(ValueError, match="requires"):
        definition.validate_size(1, 1)


@pytest.mark.parametrize("params", [{"inset": 8}, {"border": 8}, {"corner_radius": 9}])
def test_panel_dimension_dependent_validation(params: dict[str, int]) -> None:
    with pytest.raises(ValueError, match="ui_panel"):
        generate("ui_panel", width=16, height=16, **params)
    definition = get_generator("ui_panel")
    with pytest.raises(ValueError, match="ui_panel"):
        definition.validate_size(16, 16, definition.parameters.model_validate(params))


def test_batch_frame_identity_is_independent_of_batch_length() -> None:
    short = generate_batch("spaceship", count=2, seed=982)
    long = generate_batch("spaceship", count=4, seed=982)
    assert len(short.results) == 2
    assert short.results[0].seed == 982
    assert short.results[0].image.tobytes() == generate("spaceship", seed=982).image.tobytes()
    for index in range(2):
        assert short.results[index].seed == long.results[index].seed
        assert short.results[index].image.tobytes() == long.results[index].image.tobytes()
    assert short.results[0].image.tobytes() != short.results[1].image.tobytes()


@pytest.mark.parametrize("identifier", IDS)
def test_render_rejects_mismatched_parameter_schema(identifier: str) -> None:
    from pydantic import BaseModel

    from indie_asset_kit.palettes import get_palette

    class WrongParameters(BaseModel):
        pass

    with pytest.raises(ValueError, match="schema"):
        get_generator(identifier).render(
            32, 32, get_palette("retro_space"), random.Random(1), WrongParameters()
        )


@pytest.mark.parametrize("width", [2049, True, "32"])
def test_direct_texture_render_rejects_invalid_dimensions_before_allocation(width: object) -> None:
    from indie_asset_kit.palettes import get_palette

    definition = get_generator("texture")
    with pytest.raises(ValueError, match="width must be an integer"):
        definition.render(
            width, 32, get_palette("retro_space"), random.Random(1), definition.parameters()
        )  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="width must be an integer"):
        definition.validate_size(width, 32)  # type: ignore[arg-type]
