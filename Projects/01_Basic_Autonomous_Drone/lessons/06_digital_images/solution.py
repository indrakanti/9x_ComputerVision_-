def image_bytes(width: int, height: int) -> int:
    if width <= 0 or height <= 0:
        raise ValueError("Dimensions must be positive")
    return width * height * 3
