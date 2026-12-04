"""Stable, named seed derivation without Python's process-randomized hash()."""

import hashlib
import random


def validate_seed(seed: int) -> int:
    if type(seed) is not int or not -(2**63) <= seed < 2**128:
        raise ValueError("seed must be an integer in [-2**63, 2**128)")
    return seed


def derive_seed(seed: int, namespace: str) -> int:
    """Derive a 128-bit seed with a versioned, unambiguous UTF-8 encoding."""
    validate_seed(seed)
    if not isinstance(namespace, str) or not namespace:
        raise ValueError("seed namespace must be a nonempty string")
    payload = f"iak-seed-v1\0{seed}\0{namespace}".encode()
    return int.from_bytes(hashlib.sha256(payload).digest()[:16], "big")


def create_rng(seed: int) -> random.Random:
    """Return a fresh independent RNG; global random state is never modified."""
    return random.Random(validate_seed(seed))
