"""Cross-version parity with metric tolerance, not bitwise image equality."""
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

from dronevision.markers import save_camera, synthetic_camera


def main():
    exe = Path(sys.argv[1]).resolve()
    py = [sys.executable, "-m", "dronevision.marker_demo"]
    cpp = [str(exe)]
    a, b = [subprocess.check_output(cmd + ["demo"], text=True, timeout=30).splitlines()
            for cmd in (py, cpp)]
    expected = ["LEFT", "APPROACH", "RIGHT", "STOP", "HOLD", "HOLD", "HOLD", "HOLD"]
    if len(a) != 8 or len(b) != 8:
        raise RuntimeError("Wrong number of scenarios")
    for x, y, action in zip(a, b, expected, strict=True):
        p, q = x.split(","), y.split(",")
        if p[:2] != q[:2] or p[1] != action:
            raise RuntimeError(f"Advice mismatch: {x} / {y}")
        if not np.allclose([float(v) for v in p[2:]], [float(v) for v in q[2:]], atol=0.005):
            raise RuntimeError(f"Translation mismatch: {x} / {y}")
    for cmd in (py, cpp):
        result = subprocess.check_output(cmd + ["calibration-demo"], text=True, timeout=60)
        fx, fy, rms = map(float, result.strip().split(","))
        if abs(fx-600) > 2 or abs(fy-600) > 2 or rms >= 0.01:
            raise RuntimeError(f"Calibration recovery failed: {result}")
    # Python writes calibration; native reads it. Native generates a marker;
    # Python detects it using the same intrinsics.
    with tempfile.TemporaryDirectory() as root:
        camera, marker, frame = [str(Path(root) / name) for name in
                                 ("camera.yml", "marker.png", "frame.png")]
        save_camera(camera, synthetic_camera())
        subprocess.check_call(cpp + ["generate", "7", marker], timeout=30)
        img = cv2.imread(marker, cv2.IMREAD_GRAYSCALE)
        assert img is not None
        canvas = np.full((480, 640), 255, dtype=np.uint8)
        canvas[160:320, 240:400] = cv2.resize(img, (160, 160), interpolation=cv2.INTER_NEAREST)
        assert cv2.imwrite(frame, canvas)
        for cmd in (py, cpp):
            out = subprocess.check_output(cmd + ["image", camera, frame, "7", "0.12"],
                                          text=True, timeout=30)
            if out.split(",")[1] != "APPROACH":
                raise RuntimeError(f"Shared file test failed: {out}")
    print("Eight marker scenarios, calibration and shared files match")


if __name__ == "__main__":
    main()
