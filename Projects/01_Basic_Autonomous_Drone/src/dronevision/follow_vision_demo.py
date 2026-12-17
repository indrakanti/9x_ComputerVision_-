"""Feed generated camera frames through the detector and follower."""
import cv2
import numpy as np

from dronevision.follow import Follower, Observation
from dronevision.target import detect


def vision_trace() -> list[str]:
    follower = Follower()
    trace = []
    # x, y, width, height of a yellow rectangle, or no target.
    right = (70, 40, 20, 20)
    center = (40, 40, 20, 20)
    near = (20, 20, 60, 60)
    clipped = (0, 40, 20, 20)
    for box in (right, right, None, right, right, center, center, clipped, near):
        frame = np.zeros((100, 100, 3), dtype=np.uint8)
        if box:
            x, y, w, h = box
            cv2.rectangle(frame, (x, y), (x + w - 1, y + h - 1), (0, 255, 255), -1)
        target = detect(frame)
        observation = (
            Observation(target.centroid[0], frame.shape[1], target.coverage, target.clipped)
            if target else None
        )
        trace.append(follower.update(observation).action)
    return trace


if __name__ == "__main__":
    print(",".join(vision_trace()))
