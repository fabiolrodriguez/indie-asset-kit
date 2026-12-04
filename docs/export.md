# Export and gallery

PNG is the implemented image format. Images use RGBA with lossless pixel values
and transparency; metadata and recipes use JSON. There are no lossy formats,
animation encoders or engine-specific exporters in 0.1.

## Single images

`GenerationResult.save("ship.png", metadata=True)` writes PNG and a companion
JSON metadata file (`ship.json`). `Canvas.save("composition.png")` exports an edited canvas.
Use `.png` paths and opt into `overwrite=True` only when replacing intended
files. Filesystem errors are surfaced to callers.

## Batch layout

```python
from indie_asset_kit import generate_batch

batch = generate_batch("spaceship", count=16, width=32, height=32, seed=4281)
batch.save("output/ships", spritesheet=True, columns=4, padding=0, metadata=True)
```

Individual images are `frame_000.png`, `frame_001.png`, and so on. Optional
`spritesheet.png` packs frames in row-major order. `columns=None` selects an
automatic layout; `padding` inserts transparent space between cells. A preview
or contact sheet uses the same packed frame layout. These are independent
variations, not synthesized animations.

`metadata.json` contains reproduction data and, when a sheet is generated,
frame placement information. Preserve frame indices and positions rather than
inferring coordinates from filenames alone. `recipe.resolved.json` is included
when a resolved recipe mapping is supplied; the CLI supplies it automatically.

The `indie_asset_kit.exporters` module also exposes
`spritesheet(images, *, columns=None, padding=0)`, which returns a Canvas and a
list of frame rectangles, and `contact_sheet(images, *, columns=None, padding=4,
scale=1)`, which returns a Canvas with nearest-neighbor preview scaling. Both
accept equal-sized Pillow images. Rectangles contain `x`, `y`, `width`, `height`.

Batch save checks target collisions before writing, and does not implicitly
overwrite. Export does not promise a transaction across all files if a later
filesystem error occurs. Use a new directory for reproducible build outputs.

## Resource safeguards

Generation allows dimensions up to 2048 per axis and 4,194,304 pixels per image.
Batches contain 1–128 frames and at most 16,777,216 total source pixels. Sheet
allocation is checked independently, including padding and unused cells.
Recipe validation preflights the configured sheet layout before generation.
Smaller images are recommended for interactive iteration; some procedural
algorithms are Python loops and can be slow at the maximum dimensions.

## Regenerate the gallery

From the repository root with an installed development environment:

```sh
python scripts/generate_gallery.py
```

The script uses the fixed-seed recipes in `examples/recipes/` to write small
previews and an overview in `examples/gallery/`. Pixel-art enlargement uses
nearest-neighbor sampling. The gallery is created by the framework itself;
there are no AI images, stock images or copied game assets. Review it visually
after changing algorithms or palettes, and record output changes in the changelog.
