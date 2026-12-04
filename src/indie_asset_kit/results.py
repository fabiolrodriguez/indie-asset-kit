"""Inspectable generation results with explicit export operations."""

import platform
from dataclasses import dataclass
from importlib.metadata import version
from pathlib import Path
from typing import Any

from PIL import Image

from ._version import __version__
from .core import Canvas
from .palettes import Palette


@dataclass(frozen=True)
class GenerationResult:
    """Generated pixels and their provenance; the contained Canvas is mutable."""

    canvas: Canvas
    generator: str
    seed: int
    parameters: dict[str, Any]
    palette: Palette
    generator_version: str

    @property
    def image(self) -> Image.Image:
        """Return the underlying mutable Pillow RGBA image."""
        return self.canvas.image

    def metadata(self) -> dict[str, Any]:
        """Describe generation inputs, dimensions and relevant installed versions."""
        return {
            "schema_version": 1,
            "framework_version": __version__,
            "generator": self.generator,
            "generator_version": self.generator_version,
            "seed": self.seed,
            "parameters": dict(self.parameters),
            "palette": self.palette.to_dict(),
            "width": self.canvas.width,
            "height": self.canvas.height,
            "mode": self.image.mode,
            "environment": {
                "python": platform.python_version(),
                "pillow": version("Pillow"),
                "pyyaml": version("PyYAML"),
                "pydantic": version("pydantic"),
            },
        }

    def save(self, path: str | Path, *, overwrite: bool = False, metadata: bool = False) -> Path:
        """Save PNG and optionally a same-stem JSON sidecar, checking all targets first."""
        from .exporters import save_result

        return save_result(self, path, overwrite=overwrite, metadata=metadata)


@dataclass(frozen=True)
class BatchResult:
    """Ordered frames with reproducible seeds; generation performs no I/O."""

    results: tuple[GenerationResult, ...]
    root_seed: int = 0

    def save(
        self,
        directory: str | Path,
        *,
        spritesheet: bool = False,
        metadata: bool = True,
        overwrite: bool = False,
        columns: int | None = None,
        padding: int = 0,
        resolved_recipe: dict[str, Any] | None = None,
    ) -> list[Path]:
        """Export numbered frames, optional sheet and JSON provenance to a directory."""
        from .exporters import export_batch

        return export_batch(
            self,
            directory,
            spritesheet=spritesheet,
            metadata=metadata,
            overwrite=overwrite,
            columns=columns,
            padding=padding,
            resolved_recipe=resolved_recipe,
        )
