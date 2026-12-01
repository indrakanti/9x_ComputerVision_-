"""Reusable BGR image operations for the offline and live perception tracks."""
import cv2
import numpy as np


def validate_bgr(image: np.ndarray) -> None:
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3 or not image.size:
        raise ValueError("Expected nonempty uint8 BGR image")


def synthetic_scene() -> np.ndarray:
    """Four 40x30 solid patches: black, blue, green, yellow."""
    image = np.zeros((60, 80, 3), dtype=np.uint8)
    image[:30, 40:] = (255, 0, 0)
    image[30:, :40] = (0, 255, 0)
    image[30:, 40:] = (0, 255, 255)
    return image


def pixel_bgr(image: np.ndarray, x: int, y: int) -> tuple[int, int, int]:
    validate_bgr(image)
    if not (0 <= x < image.shape[1] and 0 <= y < image.shape[0]):
        raise ValueError("Pixel outside image")
    b, g, r = image[y, x]
    return int(b), int(g), int(r)


def to_rgb(image: np.ndarray) -> np.ndarray:
    validate_bgr(image)
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)


def to_gray(image: np.ndarray) -> np.ndarray:
    validate_bgr(image)
    return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)


def to_hsv(image: np.ndarray) -> np.ndarray:
    validate_bgr(image)
    return cv2.cvtColor(image, cv2.COLOR_BGR2HSV)


def resize_bgr(image: np.ndarray, width: int, height: int) -> np.ndarray:
    validate_bgr(image)
    if not 1 <= width <= 4096 or not 1 <= height <= 4096:
        raise ValueError("Invalid output dimensions")
    return cv2.resize(image, (width, height), interpolation=cv2.INTER_NEAREST)
