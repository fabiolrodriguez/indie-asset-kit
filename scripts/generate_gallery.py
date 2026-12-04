"""Regenerate committed previews from actual fixed-seed framework recipes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from PIL import ImageDraw, ImageFont

from indie_asset_kit import Canvas, generate_from_recipe, load_recipe
from indie_asset_kit.effects import pixel_scale
from indie_asset_kit.exporters import spritesheet

ROOT = Path(__file__).resolve().parents[1]
GENERATORS = ("spaceship", "texture", "circuit", "starfield", "ui_panel")


def build_gallery(destination: Path) -> list[Path]:
    """Generate five contact sheets and one labeled overview; overwrite deliberately."""
    destination.mkdir(parents=True, exist_ok=True)
    overview = Canvas(1120, 1040, "#101827")
    draw = ImageDraw.Draw(overview.image)
    title_font = ImageFont.load_default(size=28)
    label_font = ImageFont.load_default(size=18)
    draw.text((24, 18), "INDIE ASSET KIT  /  PROCEDURAL GALLERY", fill="#CBECF4", font=title_font)
    draw.text(
        (24, 58),
        "Fixed seeds. Original algorithms. Offline generation.",
        fill="#85B8DB",
        font=label_font,
    )
    paths = []
    manifest = {}
    for index, identifier in enumerate(GENERATORS):
        recipe_path = ROOT / "examples" / "recipes" / f"{identifier}.yaml"
        recipe = load_recipe(recipe_path)
        batch = generate_from_recipe(recipe)
        sheet, _ = spritesheet(
            [result.image for result in batch.results],
            columns=recipe.export.columns,
            padding=recipe.export.padding,
        )
        factor = max(1, min(4, 512 // max(sheet.width, sheet.height)))
        preview = pixel_scale(sheet, factor)
        path = preview.save(destination / f"{identifier}.png", overwrite=True)
        paths.append(path)
        col, row = index % 3, index // 3
        x, y = 24 + col * 368, 110 + row * 460
        draw.text((x, y), f"{identifier}  /  seed {recipe.seed}", fill="#FFB65C", font=label_font)
        # Fit without smoothing; the original enlarged preview is saved separately.
        display = sheet.image.copy()
        available = (340, 400)
        scale = min(available[0] // sheet.width, available[1] // sheet.height)
        if scale >= 1:
            display = pixel_scale(sheet, min(4, scale)).image
        else:
            from PIL import Image

            display.thumbnail(available, Image.Resampling.NEAREST)
        overview.compose(Canvas.from_image(display), x, y + 34)
        manifest[identifier] = {
            "recipe": f"examples/recipes/{identifier}.yaml",
            "resolved": recipe.to_dict(),
            "preview": f"{identifier}.png",
        }
    draw.text(
        (24, 1010),
        "Regenerate: python scripts/generate_gallery.py",
        fill="#85B8DB",
        font=label_font,
    )
    paths.append(overview.save(destination / "overview.png", overwrite=True))
    manifest_path = destination / "manifest.json"
    manifest_path.write_text(
        json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    paths.append(manifest_path)
    return paths


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "examples" / "gallery")
    args = parser.parse_args()
    for path in build_gallery(args.output):
        print(path)


if __name__ == "__main__":
    main()
