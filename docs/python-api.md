# Python API

The supported package-level interface includes `generate`, `generate_batch`,
`GenerationResult`, `BatchResult`, `Canvas`, `Palette`, `get_palette`,
`list_palettes`, `load_palette`, `get_generator`, `list_generators`, `Recipe`, `load_recipe`,
`generate_from_recipe` and `__version__`. Additional reusable drawing functions
are documented in [primitives and effects](primitives-effects.md).

## Single images and metadata

```python
from indie_asset_kit import generate

ship = generate(
    "spaceship",
    width=32,
    height=32,
    seed=42,
    palette="retro_space",
    complexity=0.8,
    engine_glow=True,
)
ship.save("ship.png", metadata=True)
print(ship.metadata())
image = ship.image  # Pillow RGBA Image
```

`generate(generator, *, width=64, height=64, seed=0,
palette="retro_space", **parameters)` validates a built-in generator ID,
dimensions, seed, palette and generator-specific parameters. It returns a
`GenerationResult` with canvas, image, generator ID/version, seed, resolved
parameters and palette. Metadata is JSON-compatible reproduction information.

`save(path, *, overwrite=False, metadata=False)` writes PNG and returns its
Path. The metadata option writes a companion JSON file. Save does not silently
replace files. Validation errors raise `ValueError`; filesystem errors retain
their normal Python exception types. Image data remains mutable: copy a canvas
before making independent edits. Metadata describes original generation inputs;
it does not record arbitrary pixel edits made afterward.

## Batches

```python
from indie_asset_kit import generate_batch

ships = generate_batch("spaceship", count=16, width=32, height=32, seed=4281)
paths = ships.save("output/ships", spritesheet=True, columns=4, metadata=True)
```

`generate_batch` accepts the same generation options plus `count=1` and returns
`BatchResult.results`, a tuple of GenerationResult objects. Frame zero uses the
root seed. Later frames use named deterministic sub-seeds; increasing count
preserves the existing prefix. Frames are variations, not animation frames.

`BatchResult.save(directory, *, spritesheet=False, metadata=True,
overwrite=False, columns=None, padding=0, resolved_recipe=None)` exports stable
frame filenames and optional sheet/metadata/resolved-recipe files. See
[export](export.md) for layout and resource limits.

## Recipes

```python
from indie_asset_kit import generate_from_recipe, load_recipe

recipe = load_recipe("examples/recipes/spaceship.yaml")
batch = generate_from_recipe(recipe)
batch.save(
    "output/recipe-ships",
    **recipe.export.model_dump(),
    resolved_recipe=recipe.to_dict(),
)
print(recipe.to_dict())
```

`generate_from_recipe(path_or_recipe, *, seed=None)` returns a BatchResult,
including when count is one. A seed override changes generation without editing
the source file. Python callers choose export options explicitly; the example
above forwards the recipe's export configuration. The CLI does this automatically.
When using a seed override, also update a saved resolved recipe to reflect
that override. `Recipe.to_dict()` resolves parameter
defaults and palette colors. See the [recipe schema](recipes.md).

## Canvas and composition

```python
from indie_asset_kit import Canvas, generate

background = Canvas(96, 64, background="#101020")
ship = generate("spaceship", width=32, height=32, seed=42)
background.compose(ship.canvas, x=32, y=16)
background.save("composition.png")
```

`Canvas(width, height, background=(0, 0, 0, 0))` wraps a Pillow RGBA image.
`Canvas.from_image(image)` converts a Pillow image. `.copy()` returns an
independent canvas; `.draw()` exposes Pillow ImageDraw. `.pixel(x, y)` reads a
pixel; passing a color writes it. `.compose(layer, x=0, y=0)` alpha-composites
onto the canvas in place and returns it, so call order defines layer order.
Colors accept the formats described in [palettes](palettes.md).

## Discovery

`list_generators()` returns explicit built-in descriptors. `get_generator(id)`
returns one descriptor, with ID, name, category, version, description, parameter
model and render function. `.to_dict()` exposes metadata and JSON schema for
automation. Registration is internal during 0.1; arbitrary modules are not loaded.

Keep generator version, IAK version, dependency versions, dimensions, seed,
resolved parameters and palette alongside production assets. Same-environment
pixel determinism is tested; cross-platform/version byte identity is not guaranteed.
