"""The stable entry points shared by Python, recipes and the CLI."""

from collections.abc import Mapping
from typing import Any

from .core import create_rng, derive_seed, validate_seed
from .core.validation import batch_dimensions, dimensions
from .generators import get_generator
from .palettes import Palette, get_palette
from .results import BatchResult, GenerationResult


def generate(
    generator: str,
    *,
    width: int = 64,
    height: int = 64,
    seed: int = 0,
    palette: str | Palette | Mapping[str, Any] = "retro_space",
    **parameters: Any,
) -> GenerationResult:
    """Generate one RGBA asset offline after strict input validation.

    Unknown generator IDs, parameters and invalid sizes/seeds raise ValueError.
    The same version, inputs and supported environment reproduce identical pixels.
    """
    dimensions(width, height)
    validate_seed(seed)
    definition = get_generator(generator)
    params = definition.parameters.model_validate(parameters)
    definition.validate_size(width, height, params)
    resolved_palette = get_palette(palette)
    canvas = definition.render(width, height, resolved_palette, create_rng(seed), params)
    return GenerationResult(
        canvas,
        definition.id,
        seed,
        params.model_dump(mode="json"),
        resolved_palette,
        definition.version,
    )


def generate_batch(
    generator: str,
    *,
    count: int = 1,
    width: int = 64,
    height: int = 64,
    seed: int = 0,
    palette: str | Palette | Mapping[str, Any] = "retro_space",
    **parameters: Any,
) -> BatchResult:
    """Generate a bounded ordered batch, with root seed for frame zero.

    Frame i>0 uses derive_seed(seed, f"frame:{i}"). Increasing count keeps all
    earlier frames unchanged. Each frame records its effective seed.
    """
    batch_dimensions(width, height, count)
    validate_seed(seed)
    results = tuple(
        generate(
            generator,
            width=width,
            height=height,
            seed=seed if index == 0 else derive_seed(seed, f"frame:{index}"),
            palette=palette,
            **parameters,
        )
        for index in range(count)
    )
    return BatchResult(results, root_seed=seed)
