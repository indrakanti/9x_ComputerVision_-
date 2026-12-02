"""Compare actual PNG outputs across languages without a GUI."""
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    exe = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp)
        py = base / "python"
        native = base / "cpp"
        py.mkdir()
        native.mkdir()
        for lesson, mode in [("06_digital_images", "pixels"), ("07_color_spaces", "colors")]:
            subprocess.run(
                [sys.executable, str(root / "lessons" / lesson / "example.py")],
                cwd=py,
                check=True,
                timeout=30,
            )
            subprocess.run([str(exe), mode], cwd=native, check=True, timeout=30)
        for name in ["pixels.png", "gray.png", "hsv_channels.png"]:
            a = cv2.imread(str(py / name), cv2.IMREAD_UNCHANGED)
            b = cv2.imread(str(native / name), cv2.IMREAD_UNCHANGED)
            if a is None or b is None or not np.array_equal(a, b):
                raise RuntimeError(f"Image parity failed: {name}")
    print("Three PNG outputs match exactly")


if __name__ == "__main__":
    main()
