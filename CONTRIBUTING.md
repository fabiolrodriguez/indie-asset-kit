# Contributing

Contributions should make procedural asset workflows easier to understand,
reproduce and extend. Read [AGENTS.md](AGENTS.md) and the
[architecture](docs/architecture.md) before changing public interfaces.

## Local development

```sh
git clone https://github.com/fabiolrodriguez/indie-asset-kit.git
cd indie-asset-kit
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev,docs]'
python -m pytest --cov=indie_asset_kit --cov-report=term-missing
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m mkdocs build --strict
python -m build
python .github/wheel_smoke.py
python scripts/generate_gallery.py
```

On Windows create the environment with `py -3.12 -m venv .venv` and activate
`.venv\Scripts\Activate.ps1`. Without activation, use `.venv/bin/python` on
POSIX or `.venv\Scripts\python` on Windows. `uv pip install -e '.[dev,docs]'`
is an optional equivalent; uv is not required. Optional pre-commit hooks use
the active development environment: install `pre-commit` separately and run
`pre-commit install` if desired.

The wheel smoke creates a temporary, isolated environment and downloads runtime
dependencies. It imports and runs the installed wheel outside the source tree.
Keep only the intended wheel in `dist/` before running it.

## Change requirements

- Work on a topic branch and keep commits focused, using Conventional Commits.
- Test public behavior and failure modes; avoid tests that merely repeat code.
- Preserve local RNG isolation. Never introduce network access during generation.
- Record parameter and output changes in CHANGELOG.md. Before 1.0, compatibility
  is best effort; changing output still requires explicit documentation.
- Document new public functions, CLI options and parameters in English.
- For visual changes add fixed-seed recipes and inspect regenerated previews.
- Add only necessary dependencies with reviewed licenses and provenance.
- Never copy assets from another game or repository without clear permission.

The initial target is at least 85% branch-inclusive overall coverage, with
particular attention to core behavior. CI also checks Linux, Windows and macOS
configurations; a configured job is not evidence that a platform has passed.

## Add a generator

1. Create a strict Pydantic parameter model in `src/indie_asset_kit/generators/`.
2. Implement a renderer accepting width, height, Palette, local Random and the
   validated parameter object, returning a Canvas.
3. Add a `GeneratorDefinition` to the explicit built-in registry. Do not add
   dynamic imports or execute recipes as code.
4. Add tests for deterministic output, seed variation, dimensions, palette
   behavior, validation and a meaningful algorithm invariant.
5. Add a fixed-seed recipe, update generator documentation and gallery workflow.
6. Run the commands above and describe any environment-specific limits in the PR.

Use `iak generators info spaceship --json` to inspect a working descriptor and
parameter schema. See [generator lifecycle](docs/architecture.md) for boundaries.

## Pull requests and review

Explain the concrete workflow, resulting behavior, tests and material limitations.
Use small changes where practical. Do not publish releases or merge protected
branches as part of a contribution. Follow the [code of conduct](CODE_OF_CONDUCT.md).
