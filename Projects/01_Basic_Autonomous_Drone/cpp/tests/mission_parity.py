import subprocess
import sys
from pathlib import Path


def main():
    exe = Path(sys.argv[1]).resolve()
    route = Path("configs/practice_route.txt").resolve()
    a = subprocess.check_output([sys.executable, "-m", "dronevision.mission_demo", str(route)],
                                text=True, timeout=30)
    b = subprocess.check_output([str(exe), str(route)], text=True, timeout=30)
    if a != b or "COMPLETE,3,LAND_REQUEST" not in a:
        raise RuntimeError(f"Mission mismatch: {a}\n{b}")
    print("Mission routes and fault traces match")


if __name__ == "__main__":
    main()
