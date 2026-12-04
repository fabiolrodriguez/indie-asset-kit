# Architecture decisions

All decisions below were made during the December 2026 bootstrap. Revisit them
when requirements provide evidence, and record the replacement rather than
silently erasing the original rationale.

## ADR 001 — Python 3.11+, src layout and standard packaging

**Accepted.** Python 3.11 provides modern typing and is available in the local
environment while retaining a useful contributor baseline. The package uses
setuptools with `pyproject.toml`, a `src` layout and the `iak` console entry point.
Standard pip and venv remain sufficient; uv is optional. CI targets Python 3.11,
3.12 and 3.14 on a practical selection of platforms, rather than every Cartesian
combination. Python 3.13 is within the supported range but has no dedicated job.

**Consequence:** support claims require actual CI evidence. A clean wheel smoke
guards against editable installs hiding packaging problems. No package publishing
or release credentials are configured.

## ADR 002 — Pillow RGBA canvases and a minimal runtime

**Accepted.** Wrap Pillow images instead of reimplementing raster operations.
Drawing helpers mutate canvases; effects return independent canvases. Direct
Pillow interoperability keeps the abstraction small and familiar.

Pydantic is justified by shared strict recipe/generator validation and JSON-schema
discovery. PyYAML provides safe YAML parsing. Argparse avoids another runtime
dependency for a bounded CLI. NumPy, Typer, MkDocs Material and mkdocstrings are
deferred: the current algorithms and documentation do not require them.

**Consequence:** some loops are Python-level and large images can be slow.
Measure representative workloads before introducing vectorization or concurrency.

## ADR 003 — Local RNGs and named sub-seeds

**Accepted.** Local Random instances avoid global-state interference. Stable
digest-based sub-seeds separate batch frames and composite stages. The first
batch frame preserves the single-generation root seed for intuitive equivalence.

**Consequence:** replay requires generator inputs and versions, not merely a seed.
Do not promise untested cross-platform/version byte identity.

## ADR 004 — Explicit registry and lightweight results

**Accepted.** Built-in descriptors hold validated parameters, metadata and render
functions. Results carry image(s) and resolved inputs. Export is separate from
rendering. There is no inheritance-heavy framework, graph engine or plugin loader.

**Consequence:** adding a built-in requires an explicit registry change. A future
plugin protocol can build on these interfaces after real extension use cases
exist. No recipe can cause arbitrary imports.

## ADR 005 — Versioned data-only recipes and output boundaries

**Accepted.** Schema version 1 accepts strict YAML/JSON mappings. Reject unknown
fields, duplicate keys, YAML aliases/anchors/merge keys and unsafe tags; bound
file sizes and allocation requests. Inline palettes keep recipes self-contained.
Output paths belong to API/CLI arguments, and overwrite must be explicit.

**Consequence:** YAML includes and expressions are unsupported. Advanced users
compose validated recipes in Python rather than relying on executable config.

## ADR 006 — Public source and asset provenance

**Accepted.** Use the proposed MIT source license, original procedural algorithms
and project-authored palettes. Do not import game-specific assets or assume
authorization to reuse another repository. Document source licensing separately
from intended asset-output permissions and third-party input obligations.

**Consequence:** the project grants permission over its own contributions without
promising legal protection for custom inputs or generated subject matter. See
[licensing](licensing.md) for dependency provenance.
