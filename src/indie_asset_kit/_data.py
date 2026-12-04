"""Bounded data-only configuration parsing, shared by palette files."""

import json
from pathlib import Path
from typing import Any

import yaml

MAX_CONFIG_BYTES = 1_048_576
MAX_CONFIG_NODES = 16_384
MAX_CONFIG_DEPTH = 32


def _nonfinite(value: str) -> Any:
    raise ValueError(f"JSON constants must be finite numbers, received {value}")


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate configuration key: {key!r}")
        result[key] = value
    return result


class _UniqueLoader(yaml.SafeLoader):
    pass


def _mapping(loader: _UniqueLoader, node: yaml.MappingNode) -> dict[str, Any]:
    pairs = []
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str):
            raise ValueError("configuration keys must be strings")
        pairs.append((key, loader.construct_object(value_node)))
    return _unique_pairs(pairs)


_UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping)


def load_mapping(path: str | Path) -> dict[str, Any]:
    """Load UTF-8 JSON/YAML with no aliases, duplicate keys or custom tags."""
    source = Path(path)
    if source.suffix.lower() not in (".yaml", ".yml", ".json"):
        raise ValueError("configuration must be a .yaml, .yml or .json file")
    with source.open("rb") as handle:
        raw = handle.read(MAX_CONFIG_BYTES + 1)
    if len(raw) > MAX_CONFIG_BYTES:
        raise ValueError("configuration exceeds 1 MiB")
    try:
        content = raw.decode("utf-8")
        if source.suffix.lower() == ".json":
            data = json.loads(content, object_pairs_hook=_unique_pairs, parse_constant=_nonfinite)
        else:
            depth = 0
            for count, token in enumerate(yaml.scan(content), start=1):
                if count > MAX_CONFIG_NODES:
                    raise ValueError("YAML exceeds 16,384 tokens")
                if isinstance(token, (yaml.tokens.AliasToken, yaml.tokens.AnchorToken)):
                    raise ValueError("YAML anchors and aliases are not supported")
                if isinstance(
                    token,
                    (
                        yaml.tokens.FlowMappingStartToken,
                        yaml.tokens.FlowSequenceStartToken,
                        yaml.tokens.BlockMappingStartToken,
                        yaml.tokens.BlockSequenceStartToken,
                    ),
                ):
                    depth += 1
                    if depth > MAX_CONFIG_DEPTH:
                        raise ValueError("configuration nesting exceeds 32 levels")
                elif isinstance(
                    token,
                    (
                        yaml.tokens.FlowMappingEndToken,
                        yaml.tokens.FlowSequenceEndToken,
                        yaml.tokens.BlockEndToken,
                    ),
                ):
                    depth -= 1
            data = yaml.load(content, Loader=_UniqueLoader)
    except (UnicodeError, yaml.YAMLError, json.JSONDecodeError, RecursionError) as exc:
        raise ValueError(f"invalid configuration {source.name}: {exc}") from exc
    if not isinstance(data, dict):
        raise ValueError("configuration must contain a mapping")
    pending: list[tuple[Any, int]] = [(data, 0)]
    nodes = 0
    while pending:
        value, depth = pending.pop()
        nodes += 1
        if nodes > MAX_CONFIG_NODES or depth > MAX_CONFIG_DEPTH:
            raise ValueError("configuration exceeds 16,384 nodes or 32 nesting levels")
        if isinstance(value, dict):
            pending.extend((item, depth + 1) for item in value.values())
        elif isinstance(value, list):
            pending.extend((item, depth + 1) for item in value)
    return data
