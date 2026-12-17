import subprocess
import sys
from pathlib import Path


def main():
    exe = Path(sys.argv[1]).resolve()
    a = subprocess.check_output([sys.executable, "-m", "dronevision.mission_vision_demo"],
                                text=True, timeout=90)
    b = subprocess.check_output([str(exe)], text=True, timeout=90)
    if a != b or "course,COMPLETE,3,LAND_REQUEST" not in a or "barrier,ABORTED" not in a:
        raise RuntimeError(f"Mission vision mismatch: {a}\n{b}")
    print("Generated-image course and barrier traces match")


if __name__ == "__main__":
    main()
