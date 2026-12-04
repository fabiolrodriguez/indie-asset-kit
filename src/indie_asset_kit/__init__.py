"""Indie Asset Kit: offline, deterministic procedural game assets."""

from ._version import __version__
from .api import generate, generate_batch
from .core import Canvas
from .generators import get_generator, list_generators
from .palettes import Palette, get_palette, list_palettes, load_palette
from .recipes import Recipe, generate_from_recipe, load_recipe
from .results import BatchResult, GenerationResult

__all__ = [
    "BatchResult",
    "Canvas",
    "GenerationResult",
    "Palette",
    "Recipe",
    "__version__",
    "generate",
    "generate_batch",
    "generate_from_recipe",
    "get_generator",
    "get_palette",
    "list_generators",
    "list_palettes",
    "load_palette",
    "load_recipe",
]
