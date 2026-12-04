# Contributor workflow

Create a virtual environment in a checkout and install development/documentation
extras:

```sh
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

Windows uses `.venv\Scripts\Activate.ps1`. Standard pip is the baseline;
uv is optional. The wheel smoke installs dependencies into a fresh temporary
environment and tests outside the checkout, so it may need network access at
installation time. Generation itself remains offline.

Use a focused branch and Conventional Commits. Preserve other people's changes.
New public behavior needs English documentation, meaningful tests and changelog
entries. API/output changes during 0.x are allowed when explained. Do not add
telemetry, AI inference, mandatory cloud services or engine dependencies.

## Implement a generator

Use a built-in in `src/indie_asset_kit/generators/builtin.py` as the starting
point. Create a strict Pydantic model, a renderer taking validated inputs and
a local RNG, and an explicit GeneratorDefinition. Supply size validation when
geometry has a minimum usable size. Return an RGBA Canvas without writing files.

```sh
iak generators info spaceship --json
iak recipe init spaceship --output new-ship.yaml
```

Add tests for dimensions, input boundaries, determinism, intended seed variation,
palette behavior and an algorithm-specific invariant. Add a fixed-seed recipe,
document parameters and limitations, and inspect the generated gallery. The
registry is the current extension mechanism; dynamic modules are unsupported.

Read the root AGENTS.md and CONTRIBUTING.md in the source checkout for the full
review checklist, Git workflow, code of conduct and issue-reporting guidance.
See [architecture](architecture.md) and [decisions](decisions.md) for rationale.
