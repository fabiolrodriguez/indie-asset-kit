"""Original procedural algorithms for five small, composable asset families.

All stochastic state comes from the supplied RNG. Texture noise is periodic
bilinear value noise sampled across an inclusive torus: the first and last
pixel sample the same point, making opposite edge pixels identical.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from random import Random
from typing import Any, Literal

from PIL import Image, ImageDraw, ImageFilter
from pydantic import BaseModel, ConfigDict, Field

from indie_asset_kit.core import Canvas, derive_seed
from indie_asset_kit.core.validation import dimensions
from indie_asset_kit.palettes import Palette

Color = tuple[int, int, int, int]


class Parameters(BaseModel):
    """Generator configuration rejects coercion and unsupported fields."""

    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False, frozen=True)


class SpaceshipParameters(Parameters):
    complexity: float = Field(default=0.65, ge=0, le=1)
    outline: bool = True
    engine_glow: bool = True


class TextureParameters(Parameters):
    pattern: Literal["noise", "checker"] = "noise"
    scale: int = Field(default=8, ge=2, le=32)
    octaves: int = Field(default=3, ge=1, le=4)
    contrast: float = Field(default=1.0, ge=0.1, le=4)


class CircuitParameters(Parameters):
    density: float = Field(default=0.45, ge=0, le=1)
    grid: int = Field(default=8, ge=4, le=64)
    trace_width: int = Field(default=1, ge=1, le=3)


class StarfieldParameters(Parameters):
    density: float = Field(default=0.012, ge=0, le=0.1)
    layers: int = Field(default=3, ge=1, le=5)
    glow: bool = True


class PanelParameters(Parameters):
    border: int = Field(default=2, ge=1, le=8)
    corner_radius: int = Field(default=6, ge=0, le=32)
    inset: int = Field(default=5, ge=1, le=32)
    rivets: bool = True


def _minimum(width: int, height: int, minimum: int, generator: str) -> None:
    dimensions(width, height)
    if min(width, height) < minimum:
        raise ValueError(f"{generator} requires width and height >= {minimum}")


def _shade(color: Color, factor: float) -> Color:
    return (
        min(255, round(color[0] * factor)),
        min(255, round(color[1] * factor)),
        min(255, round(color[2] * factor)),
        color[3],
    )


def _symmetric_rectangle(
    draw: ImageDraw.ImageDraw,
    width: int,
    left: int,
    top: int,
    right: int,
    bottom: int,
    color: Color,
) -> None:
    draw.rectangle((left, top, right, bottom), fill=color)
    draw.rectangle((width - 1 - right, top, width - 1 - left, bottom), fill=color)


def _spaceship(
    width: int, height: int, palette: Palette, rng: Random, parameters: BaseModel
) -> Canvas:
    if not isinstance(parameters, SpaceshipParameters):
        raise ValueError("spaceship parameters have the wrong schema")
    _minimum(width, height, 16, "spaceship")
    p = parameters
    canvas = Canvas(width, height)
    center = (width - 1) / 2
    top, bottom = max(2, height // 10), height - max(4, height // 7)
    # A piecewise symmetric silhouette provides a narrow nose, broad wings,
    # and a tapered stern. Independent anchors make different ship classes.
    anchors = [
        (top, rng.uniform(0.025, 0.055)),
        (top + (bottom - top) * 0.30, rng.uniform(0.10, 0.16)),
        (top + (bottom - top) * 0.62, rng.uniform(0.30, 0.43)),
        (top + (bottom - top) * 0.84, rng.uniform(0.22, 0.38)),
        (bottom, rng.uniform(0.08, 0.15)),
    ]
    mask = Image.new("L", (width, height))
    mask_draw = ImageDraw.Draw(mask)
    anchor = 0
    for y in range(top, bottom + 1):
        while anchor < len(anchors) - 2 and y > anchors[anchor + 1][0]:
            anchor += 1
        y0, r0 = anchors[anchor]
        y1, r1 = anchors[anchor + 1]
        radius = (r0 + (r1 - r0) * ((y - y0) / (y1 - y0))) * width
        left = max(1, math.ceil(center - radius))
        mask_draw.line((left, y, width - 1 - left, y), fill=255)
    if p.outline:
        canvas.image.paste(
            palette.color("outline", 0), (0, 0), mask.filter(ImageFilter.MaxFilter(3))
        )
    hull = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(hull)
    primary = palette.color("primary", 1)
    shadow = palette.color("shadow", 0)
    draw.rectangle((0, 0, width - 1, height - 1), fill=primary)
    # Center-distance lighting preserves exact bilateral pixel symmetry.
    edge = max(1, width // 7)
    for x in range((width + 1) // 2):
        factor = 0.65 + 0.35 * (1 - abs(x - center) / max(1, center))
        color = _shade(primary, factor)
        draw.line((x, top, x, bottom), fill=color)
        draw.line((width - 1 - x, top, width - 1 - x, bottom), fill=color)
    for _ in range(round(p.complexity * 8)):
        y = rng.randint(top + 2, bottom - 1)
        x = rng.randint(edge, max(edge, width // 2 - 2))
        _symmetric_rectangle(
            draw,
            width,
            x,
            y,
            min(width // 2 - 1, x + rng.randint(0, 2)),
            min(bottom, y + rng.randint(1, 3)),
            shadow,
        )
    cockpit_width = max(1, width // 14)
    cockpit_left = int(center) - cockpit_width + 1
    cockpit_right = width - 1 - cockpit_left
    cockpit_top = top + max(2, (bottom - top) // 4)
    draw.rectangle(
        (cockpit_left, cockpit_top, cockpit_right, cockpit_top + max(2, height // 9)),
        fill=palette.color("accent", 2),
    )
    draw.line(
        (cockpit_left, cockpit_top, cockpit_right, cockpit_top),
        fill=palette.color("highlight", -1),
    )
    canvas.image.paste(hull, (0, 0), mask)
    if p.engine_glow:
        draw = ImageDraw.Draw(canvas.image)
        flame_length = rng.randint(max(2, height // 16), max(3, height // 10))
        for offset in range(flame_length):
            radius = max(0, round((1 - offset / flame_length) * width / 14))
            left = math.ceil(center - radius)
            draw.line(
                (left, bottom + 1 + offset, width - 1 - left, bottom + 1 + offset),
                fill=palette.color("highlight" if offset < 2 else "accent", 2),
            )
    return canvas


def _texture(
    width: int, height: int, palette: Palette, rng: Random, parameters: BaseModel
) -> Canvas:
    if not isinstance(parameters, TextureParameters):
        raise ValueError("texture parameters have the wrong schema")
    _minimum(width, height, 2, "texture")
    p = parameters
    colors = palette.colors
    # Low-resolution random lattices are wrapped, then interpolated. Explicit
    # endpoint handling avoids floating point seam differences at x/y == size-1.
    octaves: list[
        tuple[list[list[float]], list[tuple[int, int, float]], list[tuple[int, int, float]], float]
    ] = []
    base_seed = rng.getrandbits(128)
    for octave in range(p.octaves):
        cells = min(64, p.scale * 2**octave)
        local = Random(derive_seed(base_seed, f"texture:octave:{octave}"))
        grid = [[local.random() for _ in range(cells)] for _ in range(cells)]

        def coordinates(size: int, cells: int = cells) -> list[tuple[int, int, float]]:
            result: list[tuple[int, int, float]] = []
            for index in range(size):
                position = (index / (size - 1) * cells) if index < size - 1 else 0.0
                left = int(position) % cells
                result.append((left, (left + 1) % cells, position % 1))
            return result

        octaves.append((grid, coordinates(width), coordinates(height), 0.5**octave))
    weight_total = sum(octave[3] for octave in octaves)
    phase_x, phase_y = rng.randrange(p.scale), rng.randrange(p.scale)
    pixels = bytearray(width * height * 4)
    for y in range(height):
        for x in range(width):
            if p.pattern == "checker":
                gx = int(x / (width - 1) * p.scale) % p.scale
                gy = int(y / (height - 1) * p.scale) % p.scale
                # Force the inclusive torus endpoint even when scale is odd.
                gx = 0 if x == width - 1 else gx
                gy = 0 if y == height - 1 else gy
                value = float(((gx + phase_x) + (gy + phase_y)) % 2)
            else:
                value = 0.0
                for grid, xs, ys, weight in octaves:
                    x0, x1, fx = xs[x]
                    y0, y1, fy = ys[y]
                    a = grid[y0][x0] * (1 - fx) + grid[y0][x1] * fx
                    b = grid[y1][x0] * (1 - fx) + grid[y1][x1] * fx
                    value += (a * (1 - fy) + b * fy) * weight
                value /= weight_total
            value = min(1.0, max(0.0, (value - 0.5) * p.contrast + 0.5))
            color = colors[min(len(colors) - 1, int(value * len(colors)))]
            index = (y * width + x) * 4
            pixels[index : index + 4] = bytes(color)
    return Canvas.from_image(Image.frombytes("RGBA", (width, height), bytes(pixels)))


def _circuit(
    width: int, height: int, palette: Palette, rng: Random, parameters: BaseModel
) -> Canvas:
    if not isinstance(parameters, CircuitParameters):
        raise ValueError("circuit parameters have the wrong schema")
    _minimum(width, height, 16, "circuit")
    p = parameters
    canvas = Canvas(width, height, palette.color("background", 0))
    draw = ImageDraw.Draw(canvas.image)
    trace = palette.color("primary", 1)
    pad = palette.color("accent", 2)
    outline = palette.color("outline", 0)
    highlight = palette.color("highlight", -1)
    # Grid points remain inside the border even when the requested pitch is
    # larger than the image; traces use Manhattan elbows, never random pixels.
    xs = list(range(3, width - 3, p.grid)) or [width // 2]
    ys = list(range(3, height - 3, p.grid)) or [height // 2]
    # Use a sparse collection of local nets instead of connecting arbitrary
    # opposite sides of the board: global routes quickly saturate every grid
    # line and hide the individual circuit structures at higher densities.
    count = round(len(xs) * len(ys) * p.density * 0.35)
    if p.density > 0 and count == 0:
        count = 1
    starts = rng.sample(range(len(xs) * len(ys)), count)
    endpoints: set[tuple[int, int]] = set()
    for index, start in enumerate(starts):
        ix, iy = start % len(xs), start // len(xs)
        x, y = xs[ix], ys[iy]
        # Every twelfth net can act as a longer backbone; the rest span at
        # most three grid pitches along either axis and leave negative space.
        reach = 6 if index % 12 == 11 else rng.randint(1, 3)
        end_ix = min(len(xs) - 1, max(0, ix + rng.randint(-reach, reach)))
        end_iy = min(len(ys) - 1, max(0, iy + rng.randint(-reach, reach)))
        if (end_ix, end_iy) == (ix, iy):
            if len(xs) > 1:
                end_ix = ix + 1 if ix + 1 < len(xs) else ix - 1
            elif len(ys) > 1:
                end_iy = iy + 1 if iy + 1 < len(ys) else iy - 1
        end_x, end_y = xs[end_ix], ys[end_iy]
        elbow = (end_x, y) if rng.random() < 0.5 else (x, end_y)
        draw.line([(x, y), elbow, (end_x, end_y)], fill=trace, width=p.trace_width)
        endpoints.update(((x, y), (end_x, end_y)))
    # Most endpoints are small vias, with occasional larger solder pads.
    # Sort before consuming RNG so output never depends on set iteration.
    for px, py in sorted(endpoints):
        radius = 2 if p.grid >= 6 and rng.random() < 0.2 else 1
        draw.ellipse((px - radius, py - radius, px + radius, py + radius), fill=pad)
        draw.point((px, py), fill=outline)
    # ICs provide a second visual scale, with pins and registration marks.
    component_count = round(count / 6)
    component_w, component_h = max(4, p.grid), max(4, p.grid // 2)
    for _ in range(component_count):
        cx = rng.randint(3, max(3, width - component_w - 3))
        cy = rng.randint(3, max(3, height - component_h - 3))
        right = min(width - 2, cx + component_w)
        bottom = min(height - 2, cy + component_h)
        draw.rectangle((cx, cy, right, bottom), fill=outline, outline=trace)
        for pin_x in range(cx + 2, right, 3):
            draw.line((pin_x, cy - 2, pin_x, cy - 1), fill=highlight)
            draw.line((pin_x, bottom + 1, pin_x, min(height - 1, bottom + 2)), fill=pad)
        draw.point((cx + 2, cy + 2), fill=highlight)
    return canvas


def _starfield(
    width: int, height: int, palette: Palette, rng: Random, parameters: BaseModel
) -> Canvas:
    if not isinstance(parameters, StarfieldParameters):
        raise ValueError("starfield parameters have the wrong schema")
    p = parameters
    canvas = Canvas(width, height, palette.color("background", 0))
    draw = ImageDraw.Draw(canvas.image)
    base_seed = rng.getrandbits(128)
    colors = [
        palette.color("secondary", 1),
        palette.color("accent", 2),
        palette.color("highlight", -1),
    ]
    for layer in range(p.layers):
        local = Random(derive_seed(base_seed, f"starfield:layer:{layer}"))
        count = round(
            width * height * p.density * (p.layers - layer) / (p.layers * (p.layers + 1) / 2)
        )
        for _ in range(count):
            x, y = local.randrange(width), local.randrange(height)
            color = colors[local.randrange(len(colors))]
            color = _shade(color, 0.45 + 0.55 * ((layer + 1) / p.layers))
            radius = 0 if layer < p.layers - 1 else local.choice([0, 0, 1, 2])
            if p.glow and radius > 0:
                draw.line((x - radius - 1, y, x + radius + 1, y), fill=_shade(color, 0.35))
                draw.line((x, y - radius - 1, x, y + radius + 1), fill=_shade(color, 0.35))
            if radius:
                draw.line((x - radius, y, x + radius, y), fill=color)
                draw.line((x, y - radius, x, y + radius), fill=color)
            draw.point((x, y), fill=palette.color("highlight", -1) if radius else color)
    return canvas


def _panel(width: int, height: int, palette: Palette, rng: Random, parameters: BaseModel) -> Canvas:
    if not isinstance(parameters, PanelParameters):
        raise ValueError("ui_panel parameters have the wrong schema")
    _minimum(width, height, 16, "ui_panel")
    p = parameters
    if 2 * (p.inset + p.border) >= min(width, height):
        raise ValueError("ui_panel inset + border must be less than half the smallest dimension")
    if p.corner_radius > min(width, height) // 2:
        raise ValueError("ui_panel corner_radius must be <= half the smallest dimension")
    canvas = Canvas(width, height)
    draw = ImageDraw.Draw(canvas.image)
    primary = palette.color("primary", 1)
    outline = palette.color("outline", 0)
    highlight = palette.color("highlight", -1)
    draw.rounded_rectangle(
        (0, 0, width - 1, height - 1),
        radius=p.corner_radius,
        fill=primary,
        outline=outline,
        width=p.border,
    )
    inset = p.inset
    draw.rounded_rectangle(
        (inset, inset, width - 1 - inset, height - 1 - inset),
        radius=max(0, p.corner_radius - inset),
        fill=palette.color("background", 0),
        outline=palette.color("secondary", 2),
        width=1,
    )
    draw.line((p.corner_radius, p.border, width - p.corner_radius - 1, p.border), fill=highlight)
    # A seeded status indicator gives batch panels intentional variation.
    available = max(1, width - 2 * inset - 4)
    indicator = rng.randint(max(1, available // 5), available)
    draw.line(
        (inset + 2, height - inset - 3, inset + 1 + indicator, height - inset - 3),
        fill=palette.color("accent", 2),
        width=1,
    )
    if p.rivets:
        offset = max(2, p.border + 1)
        for x in (offset, width - 1 - offset):
            for y in (offset, height - 1 - offset):
                draw.point((x, y), fill=highlight)
    return canvas


Renderer = Callable[[int, int, Palette, Random, BaseModel], Canvas]


@dataclass(frozen=True)
class GeneratorDefinition:
    """Inspectable built-in generator contract and strict parameter schema."""

    id: str
    name: str
    description: str
    category: str
    parameters: type[BaseModel]
    render: Renderer
    version: str = "1"
    minimum_size: int = 1

    def validate_size(self, width: int, height: int, parameters: BaseModel | None = None) -> None:
        """Validate generator-specific dimensions before rendering a recipe."""
        _minimum(width, height, self.minimum_size, self.id)
        if isinstance(parameters, PanelParameters):
            if 2 * (parameters.inset + parameters.border) >= min(width, height):
                raise ValueError(
                    "ui_panel inset + border must be less than half the smallest dimension"
                )
            if parameters.corner_radius > min(width, height) // 2:
                raise ValueError("ui_panel corner_radius must be <= half the smallest dimension")

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-safe discovery information, defaults and JSON schema."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "category": self.category,
            "version": self.version,
            "minimum_size": self.minimum_size,
            "output_types": ["image/png"],
            "seed_support": True,
            "palette_support": True,
            "defaults": self.parameters().model_dump(mode="json"),
            "parameters": self.parameters.model_json_schema(),
        }


_GENERATORS = (
    GeneratorDefinition(
        "spaceship",
        "Spaceship",
        "Symmetric pixel ships with hull shading and engine flames.",
        "sprites",
        SpaceshipParameters,
        _spaceship,
        minimum_size=16,
    ),
    GeneratorDefinition(
        "texture",
        "Seamless texture",
        "Periodic value noise or repeated checker tiles with matching opposite edges.",
        "textures",
        TextureParameters,
        _texture,
        minimum_size=2,
    ),
    GeneratorDefinition(
        "circuit",
        "Circuit board",
        "Manhattan traces, plated vias and integrated circuits on a regular grid.",
        "backgrounds",
        CircuitParameters,
        _circuit,
        minimum_size=16,
    ),
    GeneratorDefinition(
        "starfield",
        "Starfield",
        "Layered seeded stars with varied colors, radii and cross glows.",
        "backgrounds",
        StarfieldParameters,
        _starfield,
    ),
    GeneratorDefinition(
        "ui_panel",
        "UI panel",
        "Rounded transparent panel with inset border, rivets and status accent.",
        "ui",
        PanelParameters,
        _panel,
        minimum_size=16,
    ),
)
_REGISTRY = {definition.id: definition for definition in _GENERATORS}


def list_generators() -> tuple[GeneratorDefinition, ...]:
    """Return built-ins in stable declaration order."""
    return _GENERATORS


def get_generator(identifier: str) -> GeneratorDefinition:
    """Resolve a built-in ID or raise an actionable ValueError."""
    if not isinstance(identifier, str) or identifier not in _REGISTRY:
        raise ValueError(f"Unknown generator {identifier!r}; choose from: {', '.join(_REGISTRY)}")
    return _REGISTRY[identifier]
