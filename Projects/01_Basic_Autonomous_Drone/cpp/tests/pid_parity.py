"""Compare numeric traces with tolerance and exact discrete advice."""
import csv
import io
import math
import subprocess
import sys
from pathlib import Path


def main():
    exe = Path(sys.argv[1]).resolve()
    py = subprocess.check_output([sys.executable, "-m", "dronevision.pid_demo"],
                                 text=True, timeout=30)
    cpp = subprocess.check_output([str(exe)], text=True, timeout=30)
    a, b = (list(csv.DictReader(io.StringIO(s))) for s in (py, cpp))
    if len(a) != len(b) or len(a) != 334:
        raise RuntimeError("Wrong trace length")
    for x, y in zip(a, b, strict=True):
        for k in ("mode", "step", "action", "forward"):
            if x[k] != y[k]:
                raise RuntimeError(f"Mismatch: {x} / {y}")
        for k in ("error", "command"):
            if not math.isclose(float(x[k]), float(y[k]), abs_tol=1e-7):
                raise RuntimeError(f"Numeric mismatch: {x} / {y}")
    print("334 PID trace rows match")


if __name__ == "__main__":
    main()
