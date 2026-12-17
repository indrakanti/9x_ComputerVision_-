"""Sparse optical flow, robust image motion and advisory hazard cues."""
from dataclasses import dataclass
from math import hypot, isfinite

import cv2
import numpy as np


@dataclass(frozen=True)
class Tracks:
    detected: int
    before: np.ndarray
    after: np.ndarray


@dataclass(frozen=True)
class Motion:
    detected: int = 0
    tracked: int = 0
    inliers: int = 0
    dx: float = 0.0
    dy: float = 0.0
    scale: float = 1.0
    confident: bool = False


def gray(image: np.ndarray) -> np.ndarray:
    if image.dtype != np.uint8 or image.size == 0:
        raise ValueError("Expected nonempty uint8 image")
    if image.ndim == 2:
        return image
    if image.ndim == 3 and image.shape[2] == 3:
        return cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    raise ValueError("Expected grayscale or BGR image")


def track(previous: np.ndarray, current: np.ndarray) -> Tracks:
    a, b = gray(previous), gray(current)
    if a.shape != b.shape or min(a.shape) < 32:
        raise ValueError("Frames must have the same size, at least 32x32")
    empty = np.empty((0, 2), dtype=np.float32)
    points = cv2.goodFeaturesToTrack(a, 200, 0.01, 8)
    if points is None:
        return Tracks(0, empty, empty)
    nxt, status, _ = cv2.calcOpticalFlowPyrLK(a, b, points, None)
    if nxt is None or status is None:
        return Tracks(len(points), empty, empty)
    p, q = points.reshape(-1, 2), nxt.reshape(-1, 2)
    valid = ((status.flatten() == 1) & np.isfinite(q).all(axis=1)
             & (q[:, 0] >= 1) & (q[:, 0] < a.shape[1]-1)
             & (q[:, 1] >= 1) & (q[:, 1] < a.shape[0]-1))
    p, q = p[valid], q[valid]
    if not len(p):
        return Tracks(len(points), empty, empty)
    back, status, _ = cv2.calcOpticalFlowPyrLK(b, a, q.reshape(-1, 1, 2), None)
    if back is None or status is None:
        return Tracks(len(points), empty, empty)
    back = back.reshape(-1, 2)
    keep = (status.flatten() == 1) & (np.linalg.norm(back-p, axis=1) <= 1)
    return Tracks(len(points), p[keep], q[keep])


def estimate_motion(previous: np.ndarray, current: np.ndarray) -> Motion:
    matches = track(previous, current)
    n = len(matches.before)
    if n < 12 or n < 0.5*matches.detected:
        return Motion(matches.detected, n)
    a, mask = cv2.estimateAffinePartial2D(matches.before, matches.after, method=cv2.RANSAC,
                                          ransacReprojThreshold=2, maxIters=1000)
    if a is None or mask is None or not np.isfinite(a).all():
        return Motion(matches.detected, n)
    valid = mask.flatten() != 0
    count = int(np.count_nonzero(valid))
    if count < 12 or count < 0.75*n:
        return Motion(matches.detected, n, count)
    # Require spatial support, not just a small textured object.
    h, w = previous.shape[:2]
    points = matches.before[valid]
    quadrants = (points[:, 0] >= w/2).astype(int) + 2*(points[:, 1] >= h/2)
    if len(np.unique(quadrants)) < 3:
        return Motion(matches.detected, n, count)
    scale = hypot(a[0, 0], a[1, 0])
    if not 0.5 <= scale <= 2:
        return Motion(matches.detected, n, count)
    center = np.array([(w-1)/2, (h-1)/2])
    delta = a[:, :2] @ center + a[:, 2] - center
    return Motion(matches.detected, n, count, float(delta[0]), float(delta[1]), scale, True)


def barrier_fraction(image: np.ndarray) -> float:
    """Fraction of central corridor occupied by red pixels (training cue only)."""
    if image.ndim != 3 or image.shape[2] != 3 or image.dtype != np.uint8:
        raise ValueError("Expected uint8 BGR image")
    h, w = image.shape[:2]
    if min(h, w) < 32:
        raise ValueError("Image too small")
    roi = image[h//4:3*h//4, w//4:3*w//4]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (0, 120, 100), (10, 255, 255))
    mask |= cv2.inRange(hsv, (170, 120, 100), (179, 255, 255))
    return cv2.countNonZero(mask) / mask.size


def perception_advice(fresh: bool, motion: Motion, red_fraction: float) -> str:
    """Never authorizes flight. OBSERVE means only no modeled warning."""
    if not fresh or not isfinite(red_fraction) or not 0 <= red_fraction <= 1:
        return "HOLD"
    if red_fraction >= 0.15:
        return "STOP_RED"
    if not motion.confident or not isfinite(motion.scale) or not 0.5 <= motion.scale <= 2:
        return "HOLD"
    if motion.scale >= 1.06:
        return "STOP_EXPANSION"
    return "OBSERVE"
