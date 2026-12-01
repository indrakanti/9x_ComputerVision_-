"""Pure Python helpers for the first student lab."""


def target_percentage(target_pixels: int, total_pixels: int) -> float:
    """Return the fraction of pixels matching a target, as a percentage."""
    if total_pixels <= 0 or not 0 <= target_pixels <= total_pixels:
        raise ValueError("Invalid pixel counts")
    return 100.0 * target_pixels / total_pixels
