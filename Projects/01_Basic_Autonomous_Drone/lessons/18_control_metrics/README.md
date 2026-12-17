# Lab 18 — Closed-loop evaluation

Compare P and PID on an identical deterministic toy plant: dt=0.1 s,
velocity += 0.25*(command/20 - velocity), error -= dt*(velocity - 0.05).
The constant disturbance makes P retain a steady offset. This is not a
Tello dynamics model.

Run `python -m dronevision.pid_demo > pid-python.csv` or
`build/pid_demo > pid-cpp.csv` (Windows: use Release executable).
The first 320 records contain P/PID error and command; the final 14
exercise the smooth follower on a scripted sequence. Plot error against
step in a spreadsheet. Run `python lessons/18_control_metrics/solution.py`
or `lab_18_control_metrics` to calculate RMS error, final absolute error,
and negative overshoot (maximum excursion past zero).

Expected defaults (rounded): P RMS 0.1333, final 0.0333, overshoot 0;
PID RMS 0.1332, final 0.0038, overshoot 0.0509. PID reduces the offset,
but adds overshoot. Try different gains, explain the tradeoff and do
not assume the simulated best gain transfers to a drone.
