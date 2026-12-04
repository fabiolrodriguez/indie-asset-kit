"""PNG/JSON exporters with bounded sheets, atomic files and explicit overwrite."""

import json
import math
import os
import tempfile
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

from PIL import Image

from .core import Canvas
from .core.validation import MAX_BATCH_PIXELS, MAX_COUNT, dimensions, integer

if TYPE_CHECKING:
    from .results import BatchResult, GenerationResult


def _check_target(path: Path, overwrite: bool) -> None:
    if type(overwrite) is not bool:
        raise ValueError("overwrite must be a boolean; pass True explicitly to replace files")
    if path.is_symlink():
        raise FileExistsError(f"refusing symlink output: {path}")
    if path.exists() and (not overwrite or not path.is_file()):
        raise FileExistsError(f"output already exists: {path}; use overwrite=True or --overwrite")


def _png_path(path: str | Path) -> Path:
    target = Path(path)
    if target.suffix.lower() != ".png":
        raise ValueError("image output must use a .png suffix")
    return target


def _atomic_write(path: Path, content: bytes, overwrite: bool) -> None:
    """Atomically publish a staged file. Hard-link creation prevents clobber races."""
    _check_target(path, overwrite)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".iak-", delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(content)
        if overwrite:
            _check_target(path, overwrite)
            os.replace(temporary, path)
        else:
            os.link(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _png_bytes(image: Image.Image) -> bytes:
    from io import BytesIO

    dimensions(*image.size)
    content = BytesIO()
    image.save(content, format="PNG", optimize=False)
    return content.getvalue()


def _json_bytes(data: dict[str, Any]) -> bytes:
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def save_png(image: Image.Image, path: str | Path, *, overwrite: bool = False) -> Path:
    """Write a PNG without silently replacing existing files."""
    target = _png_path(path)
    _check_target(target, overwrite)
    _atomic_write(target, _png_bytes(image), overwrite)
    return target


def save_result(
    result: "GenerationResult",
    path: str | Path,
    *,
    overwrite: bool = False,
    metadata: bool = False,
) -> Path:
    if type(metadata) is not bool:
        raise ValueError("metadata must be a boolean")
    target = _png_path(path)
    sidecar = target.with_suffix(".json")
    for output in [target, sidecar] if metadata else [target]:
        _check_target(output, overwrite)
    image_data = _png_bytes(result.image)
    meta_data = _json_bytes(result.metadata()) if metadata else None
    _atomic_write(target, image_data, overwrite)
    if meta_data is not None:
        _atomic_write(sidecar, meta_data, overwrite)
    return target


def validate_sheet_layout(
    count: int,
    frame_width: int,
    frame_height: int,
    columns: int | None = None,
    padding: int = 0,
) -> tuple[int, int, int]:
    """Validate a sheet allocation before generation, returning columns/width/height."""
    dimensions(frame_width, frame_height)
    integer(count, "frame count", 1, MAX_COUNT)
    integer(padding, "padding", 0, 64)
    cols = (
        math.ceil(math.sqrt(count))
        if columns is None
        else integer(columns, "columns", 1, MAX_COUNT)
    )
    cols = min(count, cols)
    rows = math.ceil(count / cols)
    width = cols * frame_width + max(0, cols - 1) * padding
    height = rows * frame_height + max(0, rows - 1) * padding
    dimensions(width, height)
    return cols, width, height


def spritesheet(
    images: Sequence[Image.Image],
    *,
    columns: int | None = None,
    padding: int = 0,
) -> tuple[Canvas, list[dict[str, int]]]:
    """Pack equal-sized images row-major with transparent inter-frame padding."""
    if not images:
        raise ValueError("spritesheet requires at least one image")
    fw, fh = images[0].size
    if any(image.size != (fw, fh) for image in images):
        raise ValueError("spritesheet frames must have matching dimensions")
    cols, width, height = validate_sheet_layout(len(images), fw, fh, columns, padding)
    sheet = Canvas(width, height)
    frames = []
    for index, image in enumerate(images):
        x, y = (index % cols) * (fw + padding), (index // cols) * (fh + padding)
        # Paste preserves source RGBA, including semitransparent edge pixels.
        sheet.image.paste(image.convert("RGBA"), (x, y))
        frames.append({"x": x, "y": y, "width": fw, "height": fh})
    return sheet, frames


def contact_sheet(
    images: Sequence[Image.Image],
    *,
    columns: int | None = None,
    padding: int = 4,
    scale: int = 1,
) -> Canvas:
    """Pack preview images and enlarge via nearest neighbor."""
    from .effects import pixel_scale

    sheet, _ = spritesheet(images, columns=columns, padding=padding)
    return pixel_scale(sheet, scale)


def export_batch(
    batch: "BatchResult",
    directory: str | Path,
    *,
    spritesheet: bool = False,
    metadata: bool = True,
    overwrite: bool = False,
    columns: int | None = None,
    padding: int = 0,
    resolved_recipe: dict[str, Any] | None = None,
) -> list[Path]:
    """Export a batch; preflight all paths and sizes before creating files.

    Writes are atomic per file. A directory export is not a multi-file transaction
    if the filesystem fails or another process changes destinations mid-export.
    """
    root = Path(directory)
    if type(spritesheet) is not bool or type(metadata) is not bool:
        raise ValueError("spritesheet and metadata must be booleans")
    if type(overwrite) is not bool:
        raise ValueError("overwrite must be a boolean; pass True explicitly to replace files")
    results = batch.results
    integer(len(results), "frame count", 1, MAX_COUNT)
    for result in results:
        dimensions(*result.image.size)
        if result.image.mode != "RGBA":
            raise ValueError("batch frames must be RGBA images")
    if sum(result.canvas.width * result.canvas.height for result in results) > MAX_BATCH_PIXELS:
        raise ValueError("batch export exceeds total pixel budget")
    if root.is_symlink():
        raise FileExistsError(f"refusing symlink output directory: {root}")
    if root.exists() and not root.is_dir():
        raise NotADirectoryError(f"output must be a directory: {root}")
    frames: list[dict[str, int]] = []
    sheet: Canvas | None = None
    if spritesheet:
        # Call the packer via its module-level name; flag is intentionally CLI-compatible.
        sheet, frames = _pack(
            [result.image for result in results], columns=columns, padding=padding
        )
    else:
        integer(padding, "padding", 0, 64)
        if columns is not None:
            integer(columns, "columns", 1, MAX_COUNT)
    names = [f"frame_{i:03d}.png" for i in range(len(results))]
    if sheet is not None:
        names.append("spritesheet.png")
    if metadata:
        names.append("metadata.json")
    if resolved_recipe is not None:
        names.append("recipe.resolved.json")
    paths = [root / name for name in names]
    for path in paths:
        _check_target(path, overwrite)
    data: dict[str, bytes] = {}
    if metadata:
        data["metadata.json"] = _json_bytes(
            {
                "schema_version": 1,
                "root_seed": batch.root_seed,
                "count": len(results),
                "frames": [
                    {
                        **result.metadata(),
                        "file": f"frame_{index:03d}.png",
                        **({"rect": frames[index]} if sheet is not None else {}),
                    }
                    for index, result in enumerate(results)
                ],
                "spritesheet": (
                    {
                        "file": "spritesheet.png",
                        "width": sheet.width,
                        "height": sheet.height,
                        "padding": padding,
                    }
                    if sheet is not None
                    else None
                ),
            }
        )
    if resolved_recipe is not None:
        data["recipe.resolved.json"] = _json_bytes(resolved_recipe)
    for index, result in enumerate(results):
        _atomic_write(root / f"frame_{index:03d}.png", _png_bytes(result.image), overwrite)
    if sheet is not None:
        _atomic_write(root / "spritesheet.png", _png_bytes(sheet.image), overwrite)
    for name, content in data.items():
        _atomic_write(root / name, content, overwrite)
    return paths


_pack = spritesheet
