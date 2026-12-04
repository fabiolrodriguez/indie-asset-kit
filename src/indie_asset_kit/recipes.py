"""Safe, strict schema-v1 recipes for reproducible batch generation."""

from __future__ import annotations

from pathlib import Path
from typing import TYPE_CHECKING, Any, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ._data import load_mapping
from .core import validate_seed
from .core.validation import batch_dimensions
from .generators import get_generator
from .palettes import get_palette

if TYPE_CHECKING:
    from .results import BatchResult


class ExportConfig(BaseModel):
    """PNG batch export options; output paths are always supplied by callers."""

    model_config = ConfigDict(extra="forbid", strict=True)

    spritesheet: bool = False
    metadata: bool = True
    columns: int | None = Field(default=None, ge=1, le=128)
    padding: int = Field(default=0, ge=0, le=64)


class Recipe(BaseModel):
    """Validated recipe with generator defaults and palette colors resolved.

    Unknown fields and implicit type coercion are rejected. Construction performs
    no generation or filesystem writes. Use :meth:`to_dict` to inspect the exact
    inputs that will be passed to the generator.
    """

    model_config = ConfigDict(extra="forbid", strict=True)

    schema_version: int = Field(default=1, ge=1, le=1)
    generator: str
    seed: int = 0
    count: int = Field(default=1, ge=1, le=128)
    width: int = Field(default=64, ge=1, le=2048)
    height: int = Field(default=64, ge=1, le=2048)
    palette: str | dict[str, Any] = "retro_space"
    parameters: dict[str, Any] = Field(default_factory=dict)
    export: ExportConfig = Field(default_factory=ExportConfig)

    @model_validator(mode="after")
    def resolve(self) -> Self:
        """Validate the generator, palette and combined allocation budget."""
        validate_seed(self.seed)
        batch_dimensions(self.width, self.height, self.count)
        definition = get_generator(self.generator)
        parameters = definition.parameters.model_validate(self.parameters)
        definition.validate_size(self.width, self.height, parameters)
        self.parameters = parameters.model_dump(mode="json")
        self.palette = get_palette(self.palette).to_dict()
        if self.export.spritesheet:
            from .exporters import validate_sheet_layout

            validate_sheet_layout(
                self.count,
                self.width,
                self.height,
                self.export.columns,
                self.export.padding,
            )
        return self

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-safe resolved data, including all schema-v1 defaults."""
        return self.model_dump(mode="json")


def load_recipe(path: str | Path) -> Recipe:
    """Read at most 1 MiB of YAML/JSON and validate a schema-v1 recipe.

    YAML anchors, aliases, merge keys, Python tags and duplicate keys are not
    supported. Relative paths are resolved against the process working directory;
    recipes cannot choose output paths or import other files.
    """
    return Recipe.model_validate(load_mapping(path))


def generate_from_recipe(
    path_or_recipe: str | Path | Recipe, *, seed: int | None = None
) -> BatchResult:
    """Generate a validated recipe without exporting any files.

    A seed override is validated by the same strict schema as an on-disk seed.
    Call the returned batch's ``save`` method to select output paths and options.
    """
    from .api import generate_batch

    recipe = path_or_recipe if isinstance(path_or_recipe, Recipe) else load_recipe(path_or_recipe)
    resolved = recipe.to_dict()
    if seed is not None:
        resolved["seed"] = seed
    recipe = Recipe.model_validate(resolved)
    return generate_batch(
        recipe.generator,
        count=recipe.count,
        width=recipe.width,
        height=recipe.height,
        seed=recipe.seed,
        palette=recipe.palette,
        **recipe.parameters,
    )
