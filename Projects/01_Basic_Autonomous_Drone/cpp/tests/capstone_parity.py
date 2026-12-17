import subprocess
import sys

py = subprocess.check_output([sys.executable, "-m", "dronevision.capstone_replay"], text=True)
cpp = subprocess.check_output([sys.argv[1]], text=True)
if py.splitlines() != cpp.splitlines():
    raise SystemExit(f"Capstone parity mismatch:\nPython:\n{py}\nC++:\n{cpp}")
assert "course,COMPLETE,3,LANDED,WAIT,ground_confirmed," in py
assert "barrier,ABORTED,0,LANDED,WAIT,ground_confirmed," in py
print(f"Matched {len(py.splitlines())} integrated decisions")
