"""Exercise actual binary IPC on generated calibrated images, without sockets."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from dronevision.capstone_live import NativeEngine, PythonEngine
from dronevision.markers import save_camera, synthetic_camera
from dronevision.mission import load_route
from dronevision.mission_vision_demo import frame
from dronevision.safety import Status

route_path = "configs/practice_route.txt"
route = load_route(route_path)
camera = synthetic_camera()
with TemporaryDirectory() as tmp:
    calibration = str(Path(tmp) / "camera.yml")
    save_camera(calibration, camera)
    py = PythonEngine(route, camera)
    cpp = NativeEngine(sys.argv[1], route_path, calibration)
    try:
        n = 0
        for flight, start, abort in (
            ("GROUND", True, False), ("AIRBORNE", False, False),
            ("AIRBORNE", False, False), ("AIRBORNE", False, False),
            ("AIRBORNE", False, False), ("AIRBORNE", False, True),
            ("GROUND", False, False),
        ):
            t = n/10
            status = Status(80, t, t, flight, n, t, True, True, True,
                            abort=abort, flight_observed_at=t)
            image = frame(route[0], False)
            a = py.step(t, status, start, image)
            b = cpp.step(t, status, start, image)
            if a != b:
                raise SystemExit(f"Worker parity mismatch: {a} != {b}")
            n += 1
        assert a[0] == "LANDED", a
    finally:
        cpp.close()
print(f"Matched {n} worker ticks")
