"""Separate-process determinism and generation with network creation disabled."""

import json
import os
import subprocess
import sys
from pathlib import Path


def test_generation_is_offline_and_independent_of_hash_randomization(tmp_path: Path) -> None:
    code = """
import socket
def blocked(*args, **kwargs):
    raise AssertionError("generation attempted network access")
socket.socket = blocked
socket.create_connection = blocked
import hashlib, json
from indie_asset_kit import generate, list_generators
checksums = {}
for definition in list_generators():
    result = generate(definition.id, seed=42)
    result.save(definition.id + ".png", overwrite=True)
    checksums[definition.id] = hashlib.sha256(result.image.tobytes()).hexdigest()
print(json.dumps(checksums, sort_keys=True))
"""
    outputs = []
    for hash_seed in ("1", "9876"):
        result = subprocess.run(
            [sys.executable, "-c", code],
            env={**os.environ, "PYTHONHASHSEED": hash_seed},
            cwd=tmp_path,
            capture_output=True,
            text=True,
            check=True,
        )
        outputs.append(json.loads(result.stdout))
    assert outputs[0] == outputs[1]
    assert len(set(outputs[0].values())) == 5
    assert len(list(tmp_path.glob("*.png"))) == 5
