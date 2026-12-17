"""Generated-image practice course, exercising real OpenCV algorithms."""
import cv2
import numpy as np

from dronevision.markers import generate_marker, synthetic_camera
from dronevision.mission import Mission, Waypoint
from dronevision.mission_demo import ROUTE
from dronevision.mission_vision import sample_from_frames


def frame(waypoint: Waypoint, near: bool, hazard: bool = False) -> np.ndarray:
    image = np.full((480, 640, 3), 35, dtype=np.uint8)
    for y in range(25, 441, 35):
        for x in range(25, 601, 39):
            shade = 100+(x*3+y*7)%150
            cv2.rectangle(image, (x, y), (x+10, y+10), (shade, shade, shade), -1)
    if waypoint.kind == "marker":
        side = 240 if near else 120
        x, y = (640-side)//2, (480-side)//2
        image[y-15:y+side+15, x-15:x+side+15] = 255
        image[y:y+side, x:x+side] = cv2.cvtColor(
            generate_marker(waypoint.marker_id, side), cv2.COLOR_GRAY2BGR)
    else:
        w, h = (360, 280) if near else (100, 80)
        x, y = (640-w)//2, (480-h)//2
        image[y:y+h, x:x+w] = (0, 255, 255)
    if hazard:
        image[140:340, 220:420] = (0, 0, 255)
    return image


def replay(hazard: bool = False):
    mission = Mission(ROUTE)
    mission.start(0)
    camera = synthetic_camera()
    trace = []
    seq = 0
    previous = None
    for waypoint in ROUTE:
        for near in (False, False, False, True, True):
            seq += 1
            current = frame(waypoint, near, hazard and seq == 3)
            # Initial view has no predecessor: use distinct synthetic static frames.
            a = current.copy() if previous is None else previous
            # A new waypoint/near scene is a staged observation, not simulated flight.
            # Use a stable pair per stage to evaluate cue logic without an artificial jump.
            if seq == 1 or near or waypoint != ROUTE[0]:
                a = current.copy()
            sample = sample_from_frames(a, current, waypoint, camera, seq, seq/10)
            d = mission.update(seq/10+0.01, sample)
            trace.append(d)
            previous = current
            if d.state == "ABORTED":
                return trace
    return trace


def main():
    for name, hazard in (("course", False), ("barrier", True)):
        for d in replay(hazard):
            print(f"{name},{d.state},{d.waypoint},{d.action},{d.reason}")


if __name__ == "__main__":
    main()
