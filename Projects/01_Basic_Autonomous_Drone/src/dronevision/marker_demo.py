"""Generate marker scenes, calibrate, or inspect a calibrated still image."""
import argparse
from pathlib import Path

import cv2
import numpy as np

from dronevision.markers import (
    calibrate_images,
    generate_marker,
    load_camera,
    marker_advice,
    save_camera,
    synthetic_calibration,
    synthetic_camera,
)

SCENES = ("left", "center", "right", "near", "wrong", "duplicate", "lost", "high")


def scene(name: str) -> np.ndarray:
    frame = np.full((480, 640), 255, dtype=np.uint8)
    poses = {
        "left": [(7, 100, 180, 120)],
        "center": [(7, 260, 180, 120)],
        "right": [(7, 420, 180, 120)],
        "near": [(7, 200, 120, 240)],
        "wrong": [(8, 260, 180, 120)],
        "duplicate": [(7, 100, 180, 120), (7, 420, 180, 120)],
        "lost": [],
        "high": [(7, 260, 40, 120)],
    }
    for marker_id, x, y, size in poses[name]:
        frame[y:y+size, x:x+size] = generate_marker(marker_id, size)
    return frame


def print_advice(name, frame, camera, marker_id=7, side_m=0.12):
    action, pose = marker_advice(frame, camera, marker_id, side_m)
    values = pose.translation if pose else (0., 0., 0.)
    print(f"{name},{action},{values[0]:.6f},{values[1]:.6f},{values[2]:.6f}")


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="mode", required=True)
    sub.add_parser("demo")
    sub.add_parser("calibration-demo")
    gen = sub.add_parser("generate")
    gen.add_argument("id", type=int)
    gen.add_argument("output", type=Path)
    cal = sub.add_parser("calibrate")
    cal.add_argument("output")
    cal.add_argument("square_m", type=float)
    cal.add_argument("images", nargs="+")
    read = sub.add_parser("image")
    read.add_argument("calibration")
    read.add_argument("image")
    read.add_argument("id", type=int)
    read.add_argument("side_m", type=float)
    args = p.parse_args()
    if args.mode == "demo":
        for name in SCENES:
            print_advice(name, scene(name), synthetic_camera())
    elif args.mode == "calibration-demo":
        c, rms = synthetic_calibration()
        print(f"{c.matrix[0,0]:.6f},{c.matrix[1,1]:.6f},{rms:.6f}")
    elif args.mode == "generate":
        # White margin is required for a printed marker.
        marked = cv2.copyMakeBorder(generate_marker(args.id, 600), 100, 100, 100, 100,
                                   cv2.BORDER_CONSTANT, value=255)
        if not cv2.imwrite(str(args.output), marked):
            raise ValueError("Cannot write marker")
    elif args.mode == "calibrate":
        c, rms = calibrate_images(args.images, args.square_m)
        save_camera(args.output, c)
        print(f"Calibration RMS (px): {rms:.6f}")
    else:
        img = cv2.imread(args.image)
        if img is None:
            raise ValueError("Cannot read image")
        print_advice("image", img, load_camera(args.calibration), args.id, args.side_m)


if __name__ == "__main__":
    main()
