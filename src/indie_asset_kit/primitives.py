"""Composable drawing building blocks. Drawing functions mutate their canvas."""

import math
from collections.abc import Sequence

from PIL import Image, ImageChops

from .core import Canvas, create_rng
from .core.validation import integer
from .palettes import ColorLike, Palette, get_palette, parse_color

Point = tuple[int, int]
Box = tuple[int, int, int, int]


def line(canvas: Canvas, start: Point, end: Point, color: ColorLike, width: int = 1) -> Canvas:
    """Draw a clipped straight line in place."""
    integer(width, "line width", 1, 256)
    canvas.draw().line((start, end), fill=parse_color(color), width=width)
    return canvas


def rectangle(
    canvas: Canvas,
    box: Box,
    fill: ColorLike,
    *,
    outline: ColorLike | None = None,
    width: int = 1,
) -> Canvas:
    integer(width, "border width", 1, 256)
    canvas.draw().rectangle(
        box,
        fill=parse_color(fill),
        outline=parse_color(outline) if outline else None,
        width=width,
    )
    return canvas


def ellipse(canvas: Canvas, box: Box, fill: ColorLike) -> Canvas:
    canvas.draw().ellipse(box, fill=parse_color(fill))
    return canvas


def polygon(canvas: Canvas, points: Sequence[Point], fill: ColorLike) -> Canvas:
    if len(points) < 3:
        raise ValueError("polygon requires at least three points")
    canvas.draw().polygon(list(points), fill=parse_color(fill))
    return canvas


def grid(canvas: Canvas, spacing: int = 8, color: ColorLike = (255, 255, 255, 64)) -> Canvas:
    integer(spacing, "grid spacing", 1, 2048)
    for x in range(0, canvas.width, spacing):
        line(canvas, (x, 0), (x, canvas.height - 1), color)
    for y in range(0, canvas.height, spacing):
        line(canvas, (0, y), (canvas.width - 1, y), color)
    return canvas


def gradient(
    width: int, height: int, start: ColorLike, end: ColorLike, *, vertical: bool = True
) -> Canvas:
    """Create a linear RGBA ramp including both endpoints (one-pixel uses start)."""
    canvas = Canvas(width, height)
    a, b = parse_color(start), parse_color(end)
    length = height if vertical else width
    draw = canvas.draw()
    for i in range(length):
        t = i / max(1, length - 1)
        color = tuple(round(a[j] * (1 - t) + b[j] * t) for j in range(4))
        if vertical:
            draw.line((0, i, width - 1, i), fill=color)
        else:
            draw.line((i, 0, i, height - 1), fill=color)
    return canvas


def noise(
    width: int, height: int, *, seed: int = 0, palette: Palette | str = "retro_space"
) -> Canvas:
    """Create independent uniformly sampled palette pixels with a local RNG."""
    canvas = Canvas(width, height)
    colors = get_palette(palette).colors
    rng = create_rng(seed)
    canvas.image.putdata([rng.choice(colors) for _ in range(width * height)])
    return canvas


def mask(canvas: Canvas, alpha: Image.Image) -> Canvas:
    """Return a copy with alpha multiplied by an equally sized grayscale mask."""
    if alpha.size != canvas.image.size or alpha.mode != "L":
        raise ValueError("mask must be an L-mode image matching the canvas dimensions")
    result = canvas.copy()
    result.image.putalpha(ImageChops.multiply(canvas.image.getchannel("A"), alpha))
    return result


def periodic_noise(width: int, height: int, *, seed: int = 0, waves: int = 8) -> Image.Image:
    """Create a smooth grayscale periodic field, with duplicate boundary samples.

    Integer-frequency cosine waves evaluated on [0, 2π] make opposite edge
    samples identical. Duplicate edges suit tile validation but introduce one
    repeated sample per tile. This is not Perlin/simplex noise.
    """
    canvas = Canvas(width, height)
    integer(waves, "waves", 1, 32)
    rng = create_rng(seed)
    components = [
        (rng.randint(1, 4), rng.randint(1, 4), rng.random() * math.tau) for _ in range(waves)
    ]
    values = []
    for y in range(height):
        v = (y % max(1, height - 1)) / max(1, height - 1)
        for x in range(width):
            u = (x % max(1, width - 1)) / max(1, width - 1)
            value = sum(
                math.cos(math.tau * (fx * u + fy * v) + phase) for fx, fy, phase in components
            )
            values.append(round(127.5 * (1 + value / waves)))
    image = canvas.image.convert("L")
    image.putdata(values)
    return image
