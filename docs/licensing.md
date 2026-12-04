# Licensing and dependency provenance

## Framework source

Indie Asset Kit source is distributed under the MIT License in the repository's
LICENSE file. Preserve its copyright and permission notice when redistributing
the software or substantial portions of it. This is separate from the treatment
of image output.

## Generated images

The project intends users to use, modify and sell images produced by its original
procedural algorithms and built-in palettes without requiring source-code
attribution on those images. To the extent the contributors hold rights in
generated output solely from those contributions, they permit such use without
additional conditions. This is not a promise that every output has copyright
protection, is unique, or is cleared of all third-party rights.

Your own palettes, textures or other supplied materials retain their applicable
licenses. You remain responsible for their provenance and for how output is
used. No third-party artwork, fonts, sounds or stock images are shipped in the
bootstrap; built-in palettes are original project-authored color selections.

## Runtime dependencies

The direct dependency choices were reviewed for permissive upstream licensing.
Keep dependency notices when redistributing their code or binary distributions.
This is a provenance inventory, not a legal opinion or a vulnerability audit.

| Dependency | Purpose | Upstream licensing reference |
|---|---|---|
| Pillow | Raster operations and PNG | [Pillow license](https://github.com/python-pillow/Pillow/blob/main/LICENSE): MIT-CMU in the inspected release; bundled components have additional notices |
| PyYAML | Safe YAML parsing | [PyYAML license](https://github.com/yaml/pyyaml/blob/main/LICENSE): MIT |
| Pydantic | Validation and JSON schemas | [Pydantic license](https://github.com/pydantic/pydantic/blob/main/LICENSE): MIT |
| pydantic-core | Pydantic validation engine | [pydantic-core license](https://github.com/pydantic/pydantic-core/blob/main/LICENSE): MIT |
| annotated-types | Pydantic constraint types | [annotated-types license](https://github.com/annotated-types/annotated-types/blob/main/LICENSE): MIT |
| typing-extensions | Runtime typing support | [typing-extensions license](https://github.com/python/typing_extensions/blob/main/LICENSE): Python Software Foundation terms |
| typing-inspection | Pydantic typing inspection | [typing-inspection license](https://github.com/pydantic/typing-inspection/blob/main/LICENSE): MIT |

Actual transitives vary with Pydantic/Python versions. Pillow wheels can bundle
image-codec libraries with their own notices; inspect the specific wheel's
license directory when redistributing it. The project does not ship a vendor
bundle or claim a comprehensive audit of every possible installation variant.

The bootstrap virtual environment's installed distribution metadata and license
files were inspected on 2026-12-04: Pillow 13.0.0 declares `MIT-CMU`; PyYAML 6.0.4,
Pydantic 2.14.4, pydantic-core 2.50.5, annotated-types 0.8.0 and typing-inspection
0.4.5 declare MIT; typing-extensions 4.16.0 declares `PSF-2.0`. Earlier Pillow
releases can describe the historical PIL/Pillow terms differently. Preserve the
notices from the actual distributions you redistribute, including bundled codecs.

Development and documentation dependencies are optional extras. They are not
required to generate images. Contributor tooling includes pytest, pytest-cov,
Ruff, mypy, build and MkDocs; preserve their own license notices if redistributing
those tools. Recheck license metadata and upstream changes whenever dependencies
are added or upgraded.
