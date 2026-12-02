"""Offline demonstration using generated images or a student-supplied photograph."""
import argparse
import json
from pathlib import Path

import cv2
import numpy as np

from dronevision.target import approach_decision, clean_mask, locate, yellow_mask


def scene(name: str) -> np.ndarray:
    image = np.zeros((100, 100, 3), dtype=np.uint8)
    if name == "far":
        image[40:60, 40:60] = (0, 255, 255)
        image[5, 5] = (0, 255, 255)
    elif name == "near":
        image[20:80, 20:80] = (0, 255, 255)
    elif name == "clipped":
        image[20:80, :40] = (0, 255, 255)
    elif name != "lost":
        raise ValueError("Unknown scene")
    return image


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--scene", choices=["far", "near", "clipped", "lost"], default="far")
    parser.add_argument("--image", type=Path)
    parser.add_argument("--output", type=Path, default=Path("target-output"))
    args = parser.parse_args()
    image = cv2.imread(str(args.image)) if args.image else scene(args.scene)
    if image is None:
        raise ValueError("Cannot read image")
    raw = yellow_mask(image)
    clean = clean_mask(raw)
    target = locate(clean)
    annotated = image.copy()
    if target:
        x, y, w, h = target.bbox
        cv2.rectangle(annotated, (x, y), (x+w-1, y+h-1), (0, 0, 255), 1)
    args.output.mkdir(parents=True, exist_ok=True)
    for name, data in [("raw", raw), ("clean", clean), ("annotated", annotated)]:
        if not cv2.imwrite(str(args.output / f"{name}.png"), data):
            raise RuntimeError("Cannot write image")
    print(json.dumps({
        "bbox": target.bbox if target else None,
        "pixels": target.pixels if target else 0,
        "coverage": target.coverage if target else 0,
        "centroid": target.centroid if target else None,
        "decision": approach_decision(target),
    }))


if __name__ == "__main__":
    main()
