# Indie Asset Kit contributor instructions

IAK is an offline procedural asset library. Algorithms create all assets; never
add model inference, telemetry, cloud calls, or game-engine dependencies.

## Architecture and public API

Use Python 3.11+ and a `src/indie_asset_kit` layout. `core/` wraps Pillow RGBA
images and derives local deterministic RNGs. Palettes, primitives and effects are
reusable. `generators/` contains an explicit registry and strict parameter models.
`api.py` coordinates generation; `recipes.py` validates data, `exporters.py`
writes PNG/JSON, and `cli.py` calls these same interfaces. Never evaluate recipes
or load user-specified modules. See `docs/architecture.md` and `docs/decisions.md`.

Public interfaces are exported by `indie_asset_kit.__init__` or documented in the
reference. Annotate them and document behavior and errors. API changes in 0.x
must be recorded in CHANGELOG.md. Keep abstractions small and functions cohesive.

## Development

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev,docs]'
.venv/bin/python -m pytest --cov=indie_asset_kit --cov-report=term-missing
.venv/bin/python -m ruff check .
.venv/bin/python -m ruff format --check .
.venv/bin/python -m mypy src
.venv/bin/python -m mkdocs build --strict
.venv/bin/python -m build
.venv/bin/python scripts/generate_gallery.py
```

On Windows use `.venv\Scripts\python`. Standard pip is supported; uv is optional.

## Generator checklist

- Register an explicit descriptor with ID, version, category, description,
  strict Pydantic parameters and defaults. Do not implement dynamic imports.
- Render RGBA via the provided palette and a local `random.Random` instance.
  Never touch global RNG state; use named sub-seeds for composite work.
- Test dimensions, determinism, seed variation, parameter boundaries, palette
  behavior and meaningful structural invariants. Add a fixed-seed recipe.
- Update generator reference, gallery, changelog and relevant API documentation.
- Do not copy assets or code from unrelated games. Built-in palettes are original.

## Security, dependencies and completion

Treat recipes as untrusted data. Reject unknown fields, wrong types, nonfinite
numbers, oversized requests and unsafe output names. Never overwrite unless
explicitly requested. Do not silently swallow errors. Add dependencies only for
demonstrated needs, audit licenses, and record major choices in decisions.md.
Runtime dependencies must be permissive and work offline after installation.

Before delivery run formatting, lint, types, tests, docs and package builds;
smoke-test a wheel in a clean environment and inspect gallery images. Coverage
target is 85% overall with meaningful core tests. Report checks actually run,
platform limitations and unresolved review findings. Public docs must stand alone.

Preserve user changes. Work on a dedicated branch (bootstrap uses
`feat/project-bootstrap`), make focused Conventional Commits, and never rewrite
history, merge main, publish packages, or push source without authorization.
Subagents may handle independent work with explicit file ownership; coordinate
interfaces first and independently review important API changes.
