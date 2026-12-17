"""Run identical offline fault scenarios in Python and C++."""
import subprocess
import sys

python = subprocess.check_output([sys.executable, "-m", "dronevision.safety_demo"], text=True)
native = subprocess.check_output([sys.argv[1]], text=True)
if python.splitlines() != native.splitlines():
    raise SystemExit(f"Safety parity mismatch:\nPython:\n{python}\nC++:\n{native}")
print(f"Matched {len(python.splitlines())} supervisor decisions")
