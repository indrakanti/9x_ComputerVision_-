import math
import subprocess
import sys
from pathlib import Path


def main():
    exe = Path(sys.argv[1]).resolve()
    py = subprocess.check_output([sys.executable, "-m", "dronevision.motion_demo"],
                                 text=True, timeout=60).splitlines()
    cpp = subprocess.check_output([str(exe)], text=True, timeout=60).splitlines()
    expected = ["OBSERVE", "OBSERVE", "STOP_EXPANSION", "HOLD",
                "STOP_RED", "OBSERVE", "HOLD", "HOLD"]
    if len(py) != 8 or len(cpp) != 8:
        raise RuntimeError("Wrong scenario count")
    for a, b, action in zip(py, cpp, expected, strict=True):
        x, y = a.split(","), b.split(",")
        if x[:2] != y[:2] or x[1] != action:
            raise RuntimeError(f"Decision mismatch: {a} / {b}")
        if x[0] in ("static", "translate", "expand", "stale"):
            if x[2] != "1" or y[2] != "1":
                raise RuntimeError("Expected confident motion")
            for i, tolerance in ((3, 0.3), (4, 0.3), (5, 0.02)):
                if not math.isclose(float(x[i]), float(y[i]), abs_tol=tolerance):
                    raise RuntimeError(f"Motion mismatch: {a} / {b}")
        if not math.isclose(float(x[6]), float(y[6]), abs_tol=1e-6):
            raise RuntimeError(f"Red fraction mismatch: {a} / {b}")
    print("Eight visual navigation scenarios match")


if __name__ == "__main__":
    main()
