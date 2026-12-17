"""Adapt previous vision labs into mission evidence; offline only."""
import numpy as np

from dronevision.markers import Camera, marker_advice
from dronevision.mission import Evidence, Sample, Waypoint
from dronevision.motion import barrier_fraction, estimate_motion, perception_advice
from dronevision.target import detect


def observe(image: np.ndarray, expected: Waypoint, camera: Camera,
            marker_side_m: float = 0.12) -> Evidence | None:
    if image.shape[:2] != (camera.height, camera.width):
        raise ValueError("Frame resolution differs from calibration")
    if expected.kind == "marker":
        action, pose = marker_advice(image, camera, expected.marker_id, marker_side_m)
        if pose is None or action == "HOLD":
            return None
        if action == "STOP":
            x, y, z = pose.translation
            if abs(x/z) > 0.08 or abs(y/z) > 0.15:
                return None
            action = "ARRIVED"
        return Evidence(expected, action)
    if expected.kind != "yellow":
        raise ValueError("Unknown landmark")
    target = detect(image)
    if target is None or target.clipped:
        return None
    error = 2*(target.centroid[0]+0.5)/image.shape[1]-1
    vertical = 2*(target.centroid[1]+0.5)/image.shape[0]-1
    if abs(vertical) > 0.30:
        return None
    if target.coverage >= 30:
        return Evidence(expected, "ARRIVED") if abs(error) <= 0.08 else None
    return Evidence(expected, "LEFT" if error < -0.08 else
                    "RIGHT" if error > 0.08 else "APPROACH")


def sample_from_frames(previous: np.ndarray, current: np.ndarray, expected: Waypoint,
                       camera: Camera, sequence: int, capture: float) -> Sample:
    # The mission validates actual metadata freshness; this call computes only image cues.
    hazard = perception_advice(True, estimate_motion(previous, current), barrier_fraction(current))
    evidence = observe(current, expected, camera) if hazard == "OBSERVE" else None
    return Sample(sequence, capture, hazard, evidence)
