"""Shared allocation limits; check before allocating images or batches."""

MAX_DIMENSION = 2048
MAX_PIXELS = 4_194_304
MAX_BATCH_PIXELS = 16_777_216
MAX_COUNT = 128


def integer(value: object, name: str, minimum: int, maximum: int) -> int:
    """Reject bools, coercions and values outside an inclusive integer range."""
    if type(value) is not int or not minimum <= value <= maximum:
        raise ValueError(f"{name} must be an integer between {minimum} and {maximum}")
    return value


def dimensions(width: int, height: int) -> None:
    integer(width, "width", 1, MAX_DIMENSION)
    integer(height, "height", 1, MAX_DIMENSION)
    if width * height > MAX_PIXELS:
        raise ValueError(f"image exceeds {MAX_PIXELS:,} pixels")


def batch_dimensions(width: int, height: int, count: int) -> None:
    dimensions(width, height)
    integer(count, "count", 1, MAX_COUNT)
    if width * height * count > MAX_BATCH_PIXELS:
        raise ValueError(f"batch exceeds {MAX_BATCH_PIXELS:,} total pixels")
