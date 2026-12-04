"""Pure Canvas transformations: every effect returns a new independent image."""

import math

from PIL import Image, ImageChops, ImageFilter, ImageOps

from .core import Canvas
from .core.validation import dimensions, integer
from .palettes import ColorLike, Palette, get_palette, parse_color


def outline(canvas: Canvas, color: ColorLike = "#090D18", width: int = 1) -> Canvas:
    """Add an outside square-neighborhood outline, clipped to canvas bounds."""
    integer(width, "outline width", 1, 8)
    alpha = canvas.image.getchannel("A")
    ring = ImageChops.subtract(alpha.filter(ImageFilter.MaxFilter(width * 2 + 1)), alpha)
    rgba = parse_color(color)
    layer = Image.new("RGBA", canvas.image.size, rgba)
    layer.putalpha(ring.point(lambda value: value * rgba[3] // 255))
    return Canvas.from_image(Image.alpha_composite(layer, canvas.image))


def mirror(canvas: Canvas, *, horizontal: bool = True) -> Canvas:
    """Flip left/right by default or top/bottom when horizontal=False."""
    if type(horizontal) is not bool:
        raise ValueError("horizontal must be a boolean")
    image = ImageOps.mirror(canvas.image) if horizontal else ImageOps.flip(canvas.image)
    return Canvas.from_image(image)


def pixel_scale(canvas: Canvas, factor: int = 4) -> Canvas:
    """Enlarge with integer nearest-neighbor sampling and allocation safeguards."""
    integer(factor, "scale factor", 1, 32)
    size = (canvas.width * factor, canvas.height * factor)
    dimensions(*size)
    return Canvas.from_image(canvas.image.resize(size, Image.Resampling.NEAREST))


def replace_color(canvas: Canvas, source: ColorLike, target: ColorLike) -> Canvas:
    """Replace exact RGBA matches, retaining all other pixels."""
    a, b = parse_color(source), parse_color(target)
    image = canvas.image
    # A channel-wise equality mask avoids a Python loop over every pixel.
    masks = [
        channel.point(lambda value, expected=expected: 255 if value == expected else 0)
        for channel, expected in zip(image.split(), a, strict=True)
    ]
    selection = masks[0]
    for channel in masks[1:]:
        selection = ImageChops.multiply(selection, channel)
    replacement = Image.new("RGBA", image.size, b)
    return Canvas.from_image(Image.composite(replacement, image, selection))


def palette_map(canvas: Canvas, palette: Palette | str) -> Canvas:
    """Map luminance bins to palette order, multiplying source and palette alpha."""
    colors = get_palette(palette).colors
    indices = [min(len(colors) - 1, value * len(colors) // 256) for value in range(256)]
    luminance = canvas.image.convert("L")
    channels = [luminance.point([colors[index][c] for index in indices]) for c in range(4)]
    channels[3] = ImageChops.multiply(channels[3], canvas.image.getchannel("A"))
    return Canvas.from_image(Image.merge("RGBA", tuple(channels)))


def glow(canvas: Canvas, color: ColorLike = "#85B8DB", radius: float = 2.0) -> Canvas:
    """Blur source alpha into a colored glow behind the image, clipped at edges."""
    if (
        isinstance(radius, bool)
        or not isinstance(radius, (int, float))
        or not math.isfinite(radius)
        or not 0 <= radius <= 32
    ):
        raise ValueError("glow radius must be a finite number in 0..32")
    rgba = parse_color(color)
    alpha = canvas.image.getchannel("A").filter(ImageFilter.GaussianBlur(radius))
    layer = Image.new("RGBA", canvas.image.size, rgba)
    layer.putalpha(alpha.point(lambda value: value * rgba[3] // 255))
    return Canvas.from_image(Image.alpha_composite(layer, canvas.image))
