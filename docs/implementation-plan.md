# Bootstrap plan and shared implementation contracts

1. Inspect empty repository, tools and local shared-memory conventions.
2. Establish Python 3.11+, Pillow, PyYAML, Pydantic 2, setuptools and argparse.
3. Implement deterministic core, palettes, composable primitives/effects and API.
4. In parallel implement five built-in generators; validated recipes and CLI;
   packaging, CI and documentation. Integrate centrally.
5. Add meaningful unit/integration tests, reproducible gallery and independent
   review. Run all quality gates, build/install a wheel, record limitations.
6. Commit coherent milestones and update durable project memory separately.

## Internal contracts for bootstrap contributors

- `core.Canvas(width, height, background=(0,0,0,0))`, `.image` (RGBA Pillow
  Image), `.width`, `.height`, `Canvas.from_image(image)`; drawing can use
  Pillow ImageDraw directly. Effects take Canvas and return a fresh Canvas.
- `core.derive_seed(seed: int, namespace: str) -> int`; local `random.Random`.
- `palettes.Palette`: `.name`, `.colors` tuple of RGBA, `.roles` mapping,
  `.color(role: str, fallback: int=0) -> RGBA`, `.to_dict()`;
  `get_palette(name_or_palette_or_mapping)` and `list_palettes()`.
- `generators.get_generator(id)` returns `GeneratorDefinition` with `.id`,
  `.name`, `.description`, `.category`, `.version`, `.parameters` (Pydantic model
  class), `.render(width, height, palette, rng, params) -> Canvas` and `.to_dict()`.
  `list_generators()` returns descriptors. IDs: `spaceship`, `texture`, `circuit`,
  `starfield`, `ui_panel`. Descriptors and registration belong to generator agent.
- `generate(id, *, width=64, height=64, seed=0, palette="retro_space",
  **parameters) -> GenerationResult`; invalid inputs raise `ValueError`.
- `generate_batch(id, *, count=1, width=64, height=64, seed=0,
  palette="retro_space", **parameters) -> BatchResult`.
  Frame 0 uses root seed; later frames use `derive_seed(seed, f"frame:{i}")`.
- `GenerationResult`: `.canvas`, `.image`, `.generator`, `.seed`, `.parameters`,
  `.palette`, `.generator_version`, `.metadata() -> dict`,
  `.save(path, *, overwrite=False, metadata=False) -> Path`.
- `BatchResult`: `.results` tuple; `.save(directory, *, spritesheet=False,
  metadata=True, overwrite=False, columns=None, padding=0,
  resolved_recipe=None) -> list[Path]` writes stable `frame_000.png` names,
  optional `spritesheet.png`, `metadata.json`, `recipe.resolved.json`.
- Recipe schema v1: generator; seed int default0; count 1..128 default1;
  width/height 1..2048 default64; palette name or inline mapping;
  parameters mapping; export={spritesheet:false,metadata:true,columns:null,padding:0}.
  No paths inside recipes: output directory is an explicit API/CLI argument.
  Unknown fields rejected, total batch pixels <=16,777,216. Named files
  YAML/JSON only, <=1MiB. Palette mapping: {name, colors:[hex or RGB(A)], roles:
  {role:hex or RGB(A)}}; no external palette references in recipes.
- `load_recipe(path) -> Recipe`; `Recipe.to_dict()` is resolved and JSON safe;
  `generate_from_recipe(path_or_recipe, *, seed=None) -> BatchResult`.
  CLI validates/parses using same functions and exports with recipe configuration.
- Package exports: Canvas, Palette, get_palette, list_palettes, generate,
  generate_batch, GenerationResult, BatchResult, load_recipe, Recipe,
  generate_from_recipe, get_generator, list_generators, __version__.

Canvas and exporters enforce allocation limits including composite output.
Python/CLI errors are actionable; output paths are supplied by the caller.
These contracts describe implementation coordination, not future API guarantees.
