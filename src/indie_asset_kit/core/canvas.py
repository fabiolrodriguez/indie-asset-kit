"""Small RGBA wrapper: Pillow remains the underlying image representation."""

from pathlib import Path
from typing import TYPE_CHECKING

from PIL import Image, ImageDraw

from .validation import dimensions, integer

if TYPE_CHECKING:
    from indie_asset_kit.palettes import ColorLike


class Canvas:
    """Mutable RGBA image. Drawing clips to bounds; pixel access is strict."""

    def __init__(self, width: int, height: int, background: "ColorLike" = (0, 0, 0, 0)) -> None:
        from indie_asset_kit.palettes import parse_color

        dimensions(width, height)
        self.image = Image.new("RGBA", (width, height), parse_color(background))

    @classmethod
    def from_image(cls, image: Image.Image) -> "Canvas":
        """Copy a Pillow image, converting to RGBA without retaining aliases."""
        dimensions(*image.size)
        canvas = cls(*image.size)
        canvas.image = image.convert("RGBA").copy()
        return canvas

    @property
    def width(self) -> int:
        return self.image.width

    @property
    def height(self) -> int:
        return self.image.height

    def copy(self) -> "Canvas":
        return Canvas.from_image(self.image)

    def pixel(self, x: int, y: int, color: "ColorLike | None" = None) -> tuple[int, ...]:
        """Read a pixel or replace it and return the new RGBA value."""
        from indie_asset_kit.palettes import parse_color

        integer(x, "x", 0, self.width - 1)
        integer(y, "y", 0, self.height - 1)
        if color is not None:
            self.image.putpixel((x, y), parse_color(color))
        value = self.image.getpixel((x, y))
        assert isinstance(value, tuple)
        return value

    def draw(self) -> ImageDraw.ImageDraw:
        """Expose Pillow's drawing interface on this canvas."""
        return ImageDraw.Draw(self.image)

    def compose(self, layer: "Canvas", x: int = 0, y: int = 0) -> "Canvas":
        """Alpha-composite a layer in place, clipping to the destination."""
        integer(x, "x", -MAX_POSITION, MAX_POSITION)
        integer(y, "y", -MAX_POSITION, MAX_POSITION)
        self.image.alpha_composite(layer.image, dest=(x, y))
        return self

    def save(self, path: str | Path, *, overwrite: bool = False) -> Path:
        """Write PNG only; existing files require explicit overwrite."""
        from indie_asset_kit.exporters import save_png

        return save_png(self.image, path, overwrite=overwrite)


MAX_POSITION = 1_000_000
