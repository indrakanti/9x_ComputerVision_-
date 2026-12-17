"""Compare the offline closed-loop and replay traces across languages."""
import subprocess
import sys
from pathlib import Path


def main():
    exe = Path(sys.argv[1]).resolve()
    py = subprocess.check_output([sys.executable, "-m", "dronevision.follow_demo"],
                                 text=True, timeout=30)
    cpp = subprocess.check_output([str(exe)], text=True, timeout=30)
    if py != cpp:
        raise RuntimeError(f"Follower trace mismatch:\n{py}\n{cpp}")
    print("Follower traces match")


if __name__ == "__main__":
    main()
