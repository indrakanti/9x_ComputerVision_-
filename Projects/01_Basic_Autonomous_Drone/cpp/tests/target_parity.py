"""Compare masks, geometry, coverage and decisions on four offline scenarios."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np


def main():
    exe = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        for scene in ("far", "near", "clipped", "lost"):
            py, cpp = root / scene / "py", root / scene / "cpp"
            a = subprocess.check_output(
                [sys.executable, "-m", "dronevision.target_demo",
                 "--scene", scene, "--output", str(py)], text=True, timeout=30
            )
            b = subprocess.check_output([str(exe), scene, str(cpp)], text=True, timeout=30)
            if json.loads(a) != json.loads(b):
                raise RuntimeError(f"Geometry or decision mismatch: {scene}")
            for name in ("raw.png", "clean.png", "annotated.png"):
                x = cv2.imread(str(py / name), cv2.IMREAD_UNCHANGED)
                y = cv2.imread(str(cpp / name), cv2.IMREAD_UNCHANGED)
                if x is None or y is None or not np.array_equal(x, y):
                    raise RuntimeError(f"Pixel mismatch: {scene}/{name}")
    print("Four target scenarios match")


if __name__ == "__main__":
    main()
