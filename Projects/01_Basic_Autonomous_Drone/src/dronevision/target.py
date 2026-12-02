"""Color target perception; outputs are advisory, never flight commands."""
from dataclasses import dataclass
from math import isfinite

import cv2
import numpy as np

from dronevision.vision import to_hsv


@dataclass(frozen=True)
class Target:
    bbox: tuple[int, int, int, int]
    centroid: tuple[float, float]
    pixels: int
    coverage: float
    clipped: bool


def yellow_mask(
    image: np.ndarray,
    lower: tuple[int, int, int] = (22, 120, 100),
    upper: tuple[int, int, int] = (45, 255, 255),
) -> np.ndarray:
    if len(lower) != 3 or len(upper) != 3 or any(
        not 0 <= lo <= hi <= limit
        for lo, hi, limit in zip(lower, upper, (179, 255, 255), strict=True)
    ):
        raise ValueError("Invalid HSV bounds")
    return cv2.inRange(to_hsv(image), lower, upper)


def clean_mask(mask: np.ndarray, kernel_size: int = 3) -> np.ndarray:
    if mask.ndim != 2 or mask.dtype != np.uint8 or not mask.size:
        raise ValueError("Expected nonempty uint8 mask")
    if not np.all((mask == 0) | (mask == 255)):
        raise ValueError("Expected binary mask")
    if not 1 <= kernel_size <= 31 or kernel_size % 2 == 0:
        raise ValueError("Expected odd kernel size in 1..31")
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (kernel_size, kernel_size))
    opened = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    return cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel)


def locate(mask: np.ndarray, min_pixels: int = 25) -> Target | None:
    if mask.ndim != 2 or mask.dtype != np.uint8 or not mask.size:
        raise ValueError("Expected nonempty uint8 mask")
    if not np.all((mask == 0) | (mask == 255)) or min_pixels < 1:
        raise ValueError("Invalid binary mask or minimum size")
    contours, _ = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    candidates = []
    for contour in contours:
        x, y, w, h = cv2.boundingRect(contour)
        component = np.zeros_like(mask)
        cv2.drawContours(component, [contour], -1, 255, cv2.FILLED)
        component = cv2.bitwise_and(component, mask)
        moments = cv2.moments(component, binaryImage=True)
        pixels = int(moments["m00"])
        if pixels < min_pixels:
            continue
        candidates.append(
            Target(
                (x, y, w, h),
                (moments["m10"] / pixels, moments["m01"] / pixels),
                pixels,
                100.0 * pixels / mask.size,
                x == 0 or y == 0 or x + w == mask.shape[1] or y + h == mask.shape[0],
            )
        )
    return min(candidates, key=lambda t: (-t.pixels, t.bbox), default=None)


def detect(image: np.ndarray, min_pixels: int = 25) -> Target | None:
    return locate(clean_mask(yellow_mask(image)), min_pixels)


def approach_decision(target: Target | None, stop_percent: float = 30.0) -> str:
    """Offline advice only. Clipped or absent target always means HOLD."""
    if not isfinite(stop_percent) or not 0 < stop_percent <= 100:
        raise ValueError("Invalid stop percentage")
    if target is None or target.clipped:
        return "HOLD"
    if not isfinite(target.coverage) or not 0 < target.coverage <= 100:
        return "HOLD"
    return "STOP" if target.coverage >= stop_percent else "APPROACH"
