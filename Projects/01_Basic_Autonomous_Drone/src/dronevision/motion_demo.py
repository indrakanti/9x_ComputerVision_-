"""Synthetic or recorded frame-pair analysis; never sends flight commands."""
import argparse

import cv2
import numpy as np

from dronevision.frame_health import FrameGate
from dronevision.motion import barrier_fraction, estimate_motion, perception_advice, track

SCENES = ("static", "translate", "expand", "blank", "red", "side_red", "stale", "local")


def pattern(local: bool = False) -> np.ndarray:
    image = np.full((240, 320, 3), 25, dtype=np.uint8)
    for y in range(30, 211, 30):
        for x in range(30, 291, 35):
            if local and (x >= 150 or y >= 110):
                continue
            shade = 100 + (x*3 + y*7) % 150
            cv2.rectangle(image, (x, y), (x+10, y+9), (shade, shade, shade), -1)
            cv2.circle(image, (x+16, y+13), 3, (230, 230, 230), -1)
    return image


def scene(name: str) -> tuple[np.ndarray, np.ndarray, bool]:
    a = pattern(name == "local")
    b = a.copy()
    fresh = True
    if name == "translate":
        matrix = np.array([[1., 0, 5], [0, 1., -3]])
        b = cv2.warpAffine(a, matrix, (320, 240), borderValue=(25, 25, 25))
    elif name == "expand":
        matrix = cv2.getRotationMatrix2D((159.5, 119.5), 0, 1.10)
        b = cv2.warpAffine(a, matrix, (320, 240), borderValue=(25, 25, 25))
    elif name == "blank":
        a[:] = 25
        b[:] = 25
    elif name == "red":
        b[80:160, 110:210] = (0, 0, 255)
    elif name == "side_red":
        b[80:160, :60] = (0, 0, 255)
    elif name == "stale":
        fresh = False
    elif name not in ("static", "local"):
        raise ValueError("Unknown scenario")
    return a, b, fresh


def analyze(name, a, b, fresh):
    m = estimate_motion(a, b)
    red = barrier_fraction(b)
    action = perception_advice(fresh, m, red)
    print(f"{name},{action},{int(m.confident)},{m.dx:.6f},{m.dy:.6f},"
          f"{m.scale:.6f},{red:.6f}")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("previous", nargs="?")
    p.add_argument("current", nargs="?")
    p.add_argument("overlay", nargs="?")
    args = p.parse_args()
    if args.previous is None and args.current is None:
        for name in SCENES:
            a, b, fresh = scene(name)
            gate = FrameGate()
            gate.accept(1, 1., 1.01)
            accepted = gate.accept(2, 1.1, 1.11 if fresh else 2.)
            analyze(name, a, b, accepted)
        return
    if args.previous is None or args.current is None or args.overlay is None:
        p.error("Provide previous, current and output overlay paths")
    a, b = cv2.imread(args.previous), cv2.imread(args.current)
    if a is None or b is None:
        raise ValueError("Cannot read images")
    # File replay has no real capture timestamp. Never claim live freshness.
    analyze("pair", a, b, False)
    matches = track(a, b)
    for start, end in zip(matches.before, matches.after, strict=True):
        cv2.arrowedLine(b, tuple(np.rint(start).astype(int)), tuple(np.rint(end).astype(int)),
                        (0, 255, 0), 1)
    if not cv2.imwrite(args.overlay, b):
        raise ValueError("Cannot write overlay")


if __name__ == "__main__":
    main()
