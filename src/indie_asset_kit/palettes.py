"""Original built-in palettes and strict, serializable custom RGBA palettes."""

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Any, TypeAlias

RGBA: TypeAlias = tuple[int, int, int, int]
ColorLike: TypeAlias = str | Sequence[int]


def parse_color(value: ColorLike) -> RGBA:
    """Parse #RRGGBB, #RRGGBBAA or a sequence of 3/4 integer channels."""
    if isinstance(value, str):
        if re.fullmatch(r"#[0-9a-fA-F]{6}(?:[0-9a-fA-F]{2})?", value) is None:
            raise ValueError("colors must use #RRGGBB or #RRGGBBAA")
        channels = tuple(int(value[i : i + 2], 16) for i in range(1, len(value), 2))
    elif isinstance(value, (list, tuple)):
        channels = tuple(value)
    else:
        raise ValueError("color must be a hex string or an RGB/RGBA sequence")
    if len(channels) not in (3, 4) or any(
        type(channel) is not int or not 0 <= channel <= 255 for channel in channels
    ):
        raise ValueError("color requires 3 or 4 integer channels in 0..255")
    return (channels[0], channels[1], channels[2], channels[3] if len(channels) == 4 else 255)


@dataclass(frozen=True, init=False)
class Palette:
    """Immutable color sequence with optional semantic color roles."""

    name: str
    colors: tuple[RGBA, ...]
    roles: Mapping[str, RGBA]

    def __init__(
        self,
        name: str,
        colors: Sequence[ColorLike],
        roles: Mapping[str, ColorLike] | None = None,
    ) -> None:
        if not isinstance(name, str) or not name.strip() or len(name) > 64:
            raise ValueError("palette name must contain 1..64 characters")
        if isinstance(colors, str) or not isinstance(colors, (list, tuple)):
            raise ValueError("palette colors must be a sequence")
        if not 1 <= len(colors) <= 256:
            raise ValueError("palette requires 1..256 colors")
        if roles is not None and not isinstance(roles, Mapping):
            raise ValueError("palette roles must be a mapping")
        if roles and any(not isinstance(k, str) or not k or len(k) > 64 for k in roles):
            raise ValueError("palette role names must contain 1..64 characters")
        if roles and len(roles) > 64:
            raise ValueError("palette supports at most 64 roles")
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "colors", tuple(parse_color(c) for c in colors))
        object.__setattr__(
            self, "roles", MappingProxyType({k: parse_color(v) for k, v in (roles or {}).items()})
        )

    def color(self, role: str, fallback: int = 0) -> RGBA:
        """Resolve a role, falling back to a wrapped palette color index."""
        return self.roles.get(role, self.colors[fallback % len(self.colors)])

    def to_dict(self) -> dict[str, Any]:
        """Return a JSON/YAML-compatible representation with no external paths."""
        return {
            "name": self.name,
            "colors": [list(color) for color in self.colors],
            "roles": {role: list(color) for role, color in self.roles.items()},
        }


_BUILTINS = {
    "retro_space": Palette(
        "retro_space",
        ["#101827", "#293958", "#5875A6", "#85B8DB", "#CBECF4", "#FFB65C"],
        {
            "background": "#101827",
            "outline": "#090D18",
            "shadow": "#293958",
            "primary": "#5875A6",
            "secondary": "#85B8DB",
            "highlight": "#CBECF4",
            "accent": "#FFB65C",
        },
    ),
    "verdant": Palette(
        "verdant",
        ["#102B27", "#235047", "#397C62", "#78AA75", "#D9E5A3"],
        {
            "background": "#102B27",
            "primary": "#397C62",
            "accent": "#D9E5A3",
            "shadow": "#163D33",
            "outline": "#071C18",
            "highlight": "#B1D69A",
        },
    ),
    "ember": Palette(
        "ember",
        ["#251725", "#59324A", "#A34A48", "#E38051", "#FFE2A2"],
        {
            "background": "#251725",
            "primary": "#A34A48",
            "accent": "#E38051",
            "highlight": "#FFE2A2",
            "outline": "#130F1B",
            "shadow": "#59324A",
        },
    ),
}


def list_palettes() -> list[Palette]:
    """List original built-ins in stable alphabetical order."""
    return [_BUILTINS[key] for key in sorted(_BUILTINS)]


def get_palette(value: str | Palette | Mapping[str, Any] = "retro_space") -> Palette:
    """Resolve a built-in name, Palette, or strict inline palette mapping."""
    if isinstance(value, Palette):
        return value
    if isinstance(value, str):
        if value not in _BUILTINS:
            raise ValueError(f"unknown palette {value!r}; choose {', '.join(sorted(_BUILTINS))}")
        return _BUILTINS[value]
    if not isinstance(value, Mapping):
        raise ValueError("palette must be a built-in name, Palette, or mapping")
    if set(value) - {"name", "colors", "roles"}:
        raise ValueError("palette supports only name, colors and roles")
    if "colors" not in value:
        raise ValueError("palette requires colors")
    return Palette(value.get("name", "custom"), value["colors"], value.get("roles"))


def load_palette(path: str | Path) -> Palette:
    """Load a custom palette from a bounded safe JSON/YAML mapping."""
    from ._data import load_mapping

    return get_palette(load_mapping(path))
