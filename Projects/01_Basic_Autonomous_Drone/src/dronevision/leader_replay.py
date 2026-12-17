"""Deterministic generated-image tests; not a flight dynamics simulation."""
import argparse
from dataclasses import replace

import cv2
import numpy as np

from dronevision.leader import load_profile
from dronevision.leader_vision import LeaderEngine
from dronevision.markers import generate_marker
from dronevision.safety import Status


def scene(p, side="center"):
    image = np.full((480, 640, 3), 255, dtype=np.uint8)
    for y in range(20, 450, 40):
        for x in range(20, 620, 40):
            cv2.rectangle(image, (x, y), (x+6, y+6), (50, 50, 50), -1)
    if side == "lost":
        return image
    x = {"left": 160, "right": 480}.get(side, 320)
    size = 100 if side != "near" else 280
    y = 240
    if side == "finish" or p.target_kind == 1:
        image[y-size//2-25:y+size//2+25, x-size//2-25:x+size//2+25] = 255
        marker = generate_marker(p.finish_id if side == "finish" else p.marker_id, size)
        image[y-size//2:y+size//2, x-size//2:x+size//2] = cv2.cvtColor(marker, cv2.COLOR_GRAY2BGR)
    else:
        hue = ((p.h_min + p.h_max)//2 if p.h_min <= p.h_max else p.h_min)
        hsv = np.uint8([[[hue, 255, 255]]])
        bgr = tuple(int(v) for v in cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR)[0, 0])
        image[y-size//2:y+size//2, x-size//2:x+size//2] = bgr
    return image


def trace(profile, directions=("left", "right", "left"), fault=False):
    engine = LeaderEngine(profile)
    steps = ["center", "center", "center", "center"]
    for side in directions:
        steps += [side, side, "center", "center", "near", "center"]
    steps += ["lost", "center", "center", "finish", "finish", "finish"]
    if fault:
        steps = steps[:4] + ["lost"]*30
    rows = []
    for i, side in enumerate(steps):
        t = i/10
        flight = "GROUND" if i == 0 else "AIRBORNE"
        s = Status(80, t, t, flight, i, t, True, True, True, flight_observed_at=t)
        row = engine.step(t, s, i == 0, scene(profile, side))
        rows.append((side, *row))
        if row[1] == "LAND":
            t += .1
            s = replace(s, telemetry_at=t, link_at=t, flight="GROUND", frame_sequence=i+1,
                        frame_at=t, flight_observed_at=t)
            rows.append(("ground", *engine.step(t, s, False, scene(profile, "lost"))))
            break
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="configs/leader_practice.txt")
    args = parser.parse_args()
    p = load_profile(args.profile)
    for mode in (0, 1):
        for fault in (False, True):
            for row in trace(replace(p, target_kind=mode), fault=fault):
                print(",".join(row))


if __name__ == "__main__":
    main()
