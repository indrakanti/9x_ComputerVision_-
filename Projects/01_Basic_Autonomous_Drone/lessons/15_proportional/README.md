# Lab 15 — Proportional steering

Three-bin control gives the same lateral command throughout each outer bin.
P control uses u = Kp * e, where e is normalized horizontal centroid error
from Lab 13. Limit the output: a large error must not imply an unlimited
command. Positive output translates right, negative translates left.
Units here are advisory RC integers/continuous RC-style values, not
calibrated velocities.

Run from the project root: install `python -m pip install -e .` and execute
`python lessons/15_proportional/solution.py`. Build CMake as in the project
README and run `build/lab_15_proportional` (Windows Release directory).
The solution uses the same reusable PID implementation with Ki=Kd=0.

Exercise: predict outputs for e=-0.5, 0, +0.5, +1 using Kp=30 and limit=20.
Expected: -15, 0, 15, 20. Increase Kp and inspect saturation.
