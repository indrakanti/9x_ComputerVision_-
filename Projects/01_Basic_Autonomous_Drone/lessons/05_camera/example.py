import argparse
import time

import cv2
import numpy as np


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true")
    args = parser.parse_args()
    drone = None
    reader = None
    try:
        if args.real:
            from djitellopy import Tello

            drone = Tello()
            drone.connect()
            print(f"Battery: {drone.get_battery()}%")
            drone.streamon()
            reader = drone.get_frame_read()
        deadline = time.monotonic() + 30
        while time.monotonic() < deadline:
            if reader is None:
                frame = np.zeros((480, 640, 3), dtype=np.uint8)
                cv2.circle(frame, (320, 240), 60, (0, 255, 255), -1)
            else:
                if reader.stopped:
                    raise RuntimeError("Camera reader stopped")
                frame = cv2.cvtColor(reader.frame, cv2.COLOR_RGB2BGR)
            cv2.imshow("Grounded camera preview", cv2.resize(frame, (640, 480)))
            if cv2.waitKey(30) & 0xFF in (27, ord("q")):
                break
    finally:
        try:
            if drone is not None:
                drone.end()
        finally:
            cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
