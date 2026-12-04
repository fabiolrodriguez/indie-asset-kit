"""The ``iak`` command-line interface, using the same public API as Python."""

from __future__ import annotations

import argparse
import importlib.metadata
import json
import platform
import sys
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml
from pydantic import ValidationError

from . import __version__
from .generators import get_generator, list_generators
from .palettes import get_palette, list_palettes
from .recipes import Recipe, generate_from_recipe, load_recipe


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iak", description="Create game assets through procedural algorithms."
    )
    parser.add_argument("--version", action="version", version=f"iak {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    for category in ("generators", "palettes"):
        discover = commands.add_parser(category, help=f"Discover built-in {category}.")
        actions = discover.add_subparsers(dest="action", required=True)
        listing = actions.add_parser("list", help=f"List available {category}.")
        listing.add_argument("--json", action="store_true", help="Print JSON data.")
        info = actions.add_parser("info", help="Describe one built-in item.")
        info.add_argument("identifier")
        info.add_argument("--json", action="store_true", help="Print JSON data.")

    for command in ("generate", "preview"):
        action = commands.add_parser(
            command,
            help=(
                "Generate a recipe and export PNG assets."
                if command == "generate"
                else "Export a contact sheet and its source frames."
            ),
        )
        action.add_argument("recipe", type=Path, help="YAML or JSON recipe path.")
        action.add_argument("--seed", type=int, help="Override the recipe seed.")
        action.add_argument(
            "--output", type=Path, default=Path("output"), help="Output directory (output)."
        )
        action.add_argument(
            "--overwrite", action="store_true", help="Replace existing target files."
        )

    recipe = commands.add_parser("recipe", help="Validate or initialize recipes.")
    actions = recipe.add_subparsers(dest="action", required=True)
    validate = actions.add_parser("validate", help="Validate without generating assets.")
    validate.add_argument("recipe", type=Path)
    validate.add_argument(
        "--json", action="store_true", help="Print the fully resolved recipe as JSON."
    )
    init = actions.add_parser("init", help="Print or save a generator's default recipe.")
    init.add_argument("identifier")
    init.add_argument("--output", type=Path, help="New YAML/JSON file; never overwrite.")

    doctor = commands.add_parser("doctor", help="Report local runtime versions; no network.")
    doctor.add_argument("--json", action="store_true", help="Print JSON data.")
    return parser


def _print_json(value: Any) -> None:
    print(json.dumps(value, indent=2, sort_keys=True, allow_nan=False))


def _discover(args: argparse.Namespace) -> None:
    if args.command == "generators":
        if args.action == "info":
            data: Any = get_generator(args.identifier).to_dict()
        else:
            data = [definition.to_dict() for definition in list_generators()]
    elif args.action == "info":
        data = get_palette(args.identifier).to_dict()
    else:
        data = [palette.to_dict() for palette in list_palettes()]
    if args.json or args.action == "info":
        _print_json(data)
    else:
        for item in data:
            print(f"{item.get('id', item['name'])}: {item.get('description', item['name'])}")


def _recipe_command(args: argparse.Namespace) -> None:
    if args.action == "validate":
        recipe = load_recipe(args.recipe)
        if args.json:
            _print_json(recipe.to_dict())
        else:
            print(f"Valid schema-v1 recipe: {recipe.generator} ({recipe.count} frame(s))")
        return
    get_generator(args.identifier)
    data = Recipe(generator=args.identifier).to_dict()
    if args.output is None:
        print(yaml.safe_dump(data, sort_keys=False), end="")
        return
    if args.output.suffix.lower() not in {".yaml", ".yml", ".json"}:
        raise ValueError("recipe output must use .yaml, .yml or .json")
    content = (
        json.dumps(data, indent=2, sort_keys=True) + "\n"
        if args.output.suffix.lower() == ".json"
        else yaml.safe_dump(data, sort_keys=False)
    )
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(content)
    print(f"Created {args.output}")


def _generate_command(args: argparse.Namespace) -> None:
    recipe = load_recipe(args.recipe)
    if args.seed is not None or args.command == "preview":
        resolved = recipe.to_dict()
        if args.seed is not None:
            resolved["seed"] = args.seed
        if args.command == "preview":
            resolved["export"]["spritesheet"] = True
        recipe = Recipe.model_validate(resolved)
    result = generate_from_recipe(recipe)
    options = recipe.export.model_dump()
    paths = result.save(
        args.output,
        overwrite=args.overwrite,
        resolved_recipe=recipe.to_dict(),
        **options,
    )
    for path in paths:
        print(path)


def _doctor(as_json: bool) -> None:
    data = {
        "iak": __version__,
        "python": platform.python_version(),
        "platform": platform.system(),
        "pillow": importlib.metadata.version("Pillow"),
        "pyyaml": importlib.metadata.version("PyYAML"),
        "pydantic": importlib.metadata.version("pydantic"),
        "offline_generation": True,
    }
    if as_json:
        _print_json(data)
    else:
        for name, value in data.items():
            print(f"{name}: {value}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI; return 0 on success, 2 for invalid data, 1 for I/O errors."""
    args = _parser().parse_args(argv)
    try:
        if args.command in {"generators", "palettes"}:
            _discover(args)
        elif args.command == "recipe":
            _recipe_command(args)
        elif args.command in {"generate", "preview"}:
            _generate_command(args)
        elif args.command == "doctor":
            _doctor(args.json)
    except ValidationError as exc:
        for error in exc.errors(include_url=False, include_context=False, include_input=False):
            location = ".".join(str(part) for part in error["loc"]) or "recipe"
            print(f"iak: error: {location}: {error['msg']}", file=sys.stderr)
        return 2
    except ValueError as exc:
        print(f"iak: error: {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"iak: error: {exc}", file=sys.stderr)
        return 1
    return 0
