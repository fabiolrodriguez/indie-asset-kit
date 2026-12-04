# Bootstrap delivery — 2026-12-04

## Status

Indie Asset Kit **0.1.0** is a functional, locally validated MVP on branch
`feat/project-bootstrap`. Milestones 0–5 are complete for the documented local
acceptance gates. No source push, main merge, package publication or release was
performed. The CI matrix is configured and awaits an authorized remote push.

The checkout initially had no commits or files. No legacy generator was present
in this repository; implementation started cleanly. No unrelated game code or
assets were imported. Public documentation, installation and tests stand alone.

## Architecture and delivered functionality

Python 3.11+, a src layout and setuptools provide standard pip-compatible
packaging. Pillow is the RGBA image representation; Pydantic shares strict
generator/recipe validation; PyYAML supplies safe YAML parsing; argparse avoids
another CLI dependency. NumPy and Typer were unnecessary for this implementation.
See [architecture](architecture.md) and [ADRs](decisions.md).

`generate()` returns a GenerationResult with a Canvas, Pillow image, effective
seed, generator/version, resolved parameters and palette. `generate_batch()`
returns ordered frames with stable named sub-seeds. Frame zero uses the root
seed; increasing count preserves previous frames. Generation never writes files
until an explicit save call. Reproduction guarantees cover equal pixels for the
same inputs, versions and tested environment, not untested cross-platform bytes.

The explicit registry includes `spaceship`, `texture`, `circuit`, `starfield`
and `ui_panel`. Each has strict parameters, defaults, version, size validation,
JSON-schema discovery, fixed-seed recipes and structural/determinism tests.
The circuit gallery was revised after visual review to show local routing and
clear negative space. Texture boundaries use duplicate periodic endpoint samples;
these are tileable value-noise/checker patterns, not Perlin or material simulation.

Built-in palettes are original `retro_space`, `verdant` and `ember`. Inline and
file-loaded custom RGB/RGBA/hex palettes work. Drawing primitives include lines,
rectangles, ellipses, polygons, grids, linear gradients, noise, periodic fields
and masks. Canvas provides positioning and alpha composition. Pure effects
include outline, mirror, nearest-neighbor scaling, exact color replacement,
luminance palette mapping and glow.

Schema-v1 YAML/JSON recipes reject unsupported fields, duplicate keys, aliases,
unsafe tags, invalid types and oversized configurations. They resolve defaults
and inline palette colors, support seed overrides and batch/export settings, and
cannot select arbitrary imports or output filenames. Output paths are explicit
API/CLI arguments. Configuration budgets are 1 MiB, 16,384 nodes/tokens and
32 nesting levels; images are bounded to 2048 per axis, batches to 128 frames
and 16,777,216 source pixels, with separate sheet allocation validation.

Exports include RGBA PNGs, numbered batches, spritesheets, contact sheets,
frame rectangles, JSON provenance and resolved recipe JSON. File writes are
atomic individually, with collision preflight, strict boolean overwrite opt-in
and symlink-target rejection. Multi-file exports are not filesystem transactions.
Metadata describes generation inputs rather than subsequent manual image edits.

CLI commands: `--help`, `--version`, `generators list/info`, `palettes list/info`,
`generate`, `preview`, `recipe validate/init` and `doctor`. Discovery and inspection
support JSON output. Preview writes a packed image and source frames. Exit codes
are 0 success, 2 invalid input/usage, 1 filesystem failure.

Source licensing is MIT. Original output permissions and dependency provenance
are documented separately in [licensing](licensing.md), including the actual
installed dependency license metadata. This is not a comprehensive vulnerability
or legal clearance audit.

## Verified results

All results below were centrally rerun after integration. Environment: macOS
arm64, Python 3.11.2, Pillow 13.0.0, PyYAML 6.0.4 and Pydantic 2.14.4.
Exact tool versions are in [environment.json](validation/environment.json).

| Check | Actual result |
|---|---|
| Pytest | **203 passed** |
| Coverage, including branches | **97.70%**, 960/972 statements and 273/290 branches |
| Ruff lint | Passed |
| Ruff formatting | Passed, 54 Python files |
| Strict mypy | Passed, 18 source files |
| MkDocs strict build | Passed |
| Source distribution and wheel | Built using `python -m build --no-isolation` |
| Clean wheel installation | Passed in a fresh venv outside the checkout; API and CLI exported PNGs |
| Extracted source distribution | Developer resources present; all 203 tests passed against extracted source |
| Documentation code | All 14 Python snippets executed in isolated temporary directories |
| Example scripts and recipes | Both Python scripts ran; all six recipes validated via CLI |
| Offline behavior | All five generators ran/exported with socket creation disabled |
| Separate-process determinism | Pixel hashes matched with PYTHONHASHSEED=1 and 9876 |
| Gallery | Repeat generation produced identical PNGs within this environment; overview visually inspected |
| Dependency consistency | `pip check` passed |

[Machine-readable summary](validation/summary.json) records counts and limits.
The [benchmark](validation/benchmark.json) ran three repeats per generator at
128×128 with seed 42. Median generation times were about 0.70 ms for ships,
17.10 ms for textures, 0.22 ms for circuits, 0.42 ms for starfields and 0.08 ms
for panels. These are local measurements without PNG export or import startup,
not portable performance guarantees. Texture loops are the main measured cost.

Linux, Windows, additional Python versions and Godot runtime import were **not**
executed here. CI targets Linux 3.11/3.14 and Windows/macOS 3.12, but configuration
does not establish those results. The full allowed dependency-version range was
not exhaustively tested. Asset quality received automated and visual inspection,
not a human game-production or commercial suitability certification.

## Subagent work and review

Three actual subagents were used with separate file ownership:

- `generators`: five algorithms, explicit descriptors, generator tests and
  independent review of core, palettes, API, results and exporters.
- `recipes_cli`: strict recipes, CLI, integration tests and independent export/
  resource-boundary review.
- `docs_packaging`: packaging, tooling, CI, English documentation, examples,
  dependency license inventory and executable documentation audit.

The coordinating agent implemented core, palettes, primitives/effects, public API,
results/exporters, gallery and benchmarks, integrated changes and independently
reran quality gates. There was no recursive delegation.

Review findings fixed before delivery included malformed hex acceptance,
truthy nonboolean overwrite, late validation of mutable batch-frame dimensions,
recipe/preview composite-size validation and preview resolved-option accuracy.
Additional hardening bounded YAML tokens/depth and validated dimensions before
direct texture-render allocation. No important review finding remains open.

## Repository and handoff

Local commits established the toolkit (`5328826`) and documentation/gallery/CI
(`217f6a0`); a final local delivery checkpoint records the verification report and
review corrections. Use `git log --oneline` for the final checkpoint hash.
Generated distributions, the virtual environment, docs build and coverage data
are ignored. Public source remains on the bootstrap branch. Durable project
memory is maintained separately; it is never a build dependency.

The shared project-memory entry and registry link were created locally. Their
remote publication is pending explicit owner approval after automatic approval
review rejected the proposed memory upload. This does not block using the MVP.

## Owner commands

Run from a checkout. On Windows substitute `.venv\Scripts\python` and
`.venv\Scripts\iak` for the POSIX executable paths.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev,docs]'
.venv/bin/iak --help
.venv/bin/iak generators list
.venv/bin/iak generate examples/recipes/spaceship.yaml --output output/ships
.venv/bin/iak preview examples/recipes/circuit.yaml --output output/circuit-preview
.venv/bin/python examples/python/generate_ship.py
.venv/bin/python -m pytest --cov=indie_asset_kit --cov-report=term-missing
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m mypy src
.venv/bin/python scripts/generate_gallery.py
.venv/bin/python scripts/benchmark.py --size 128 --repeat 3
.venv/bin/python -m mkdocs build --strict
.venv/bin/python -m mkdocs serve
.venv/bin/python -m build
.venv/bin/python .github/wheel_smoke.py
```

Existing output directories require deliberate `--overwrite`; fresh directories
are recommended. To inspect a starting point for a new generator:

```sh
.venv/bin/iak generators info spaceship --json
.venv/bin/iak recipe init spaceship --output new-ship.yaml
```

The second command creates a recipe, not a generator implementation. There is
no generator-code scaffolding command. Follow the [contributor checklist](contributing.md)
to add a strict parameter model, renderer, explicit registry entry, tests, docs
and recipe, then run the quality commands above.

## Next milestone and deferred scope

Next: verify configured CI after an authorized source push, try PNG/sheet import
in a real Godot project, and choose a concrete asset family/style for focused
visual improvements. Owner artistic direction is useful for target resolution,
silhouette variety, intended game palette and UI treatment; no such decision
blocks this delivered MVP. Publishing needs separate authorization.

Audio, 3D, synthesized animation, GUI, MCP, dynamic third-party generators,
advanced graph composition and additional image formats remain deferred.
No further development or background execution is implied by this report.
