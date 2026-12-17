import subprocess
import sys
from pathlib import Path

from dronevision.follow_demo import replay


def main():
    exe = Path(sys.argv[1]).resolve()
    expected = ",".join(replay())
    py = subprocess.check_output([sys.executable, "-m", "dronevision.follow_vision_demo"],
                                 text=True, timeout=30).strip()
    cpp = subprocess.check_output([str(exe)], text=True, timeout=30).strip()
    if py != expected or cpp != expected:
        raise RuntimeError(f"Vision trace mismatch: {expected} / {py} / {cpp}")
    print("Vision follower traces match")


if __name__ == "__main__":
    main()
