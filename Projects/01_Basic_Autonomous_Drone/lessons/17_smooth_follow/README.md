# Lab 17 — Smooth target following

The reusable SmoothFollower consumes Lab 13 observations. It waits for
two valid observations, applies lateral PID outside an error deadband
of +/-0.08, and limits ordinary lateral changes to 80 RC units/second.
Within the deadband it ramps lateral advice to zero before requesting
forward motion. Loss, invalid interval, invalid/clipped target or 30%
valid coverage overrides slew immediately with zero movement.
The controller does not verify timestamps or obstacle clearance; do
not send outputs to aircraft yet.

Run `python lessons/17_smooth_follow/solution.py` or `lab_17_smooth_follow`.
Expected initial requests: HOLD, RIGHT with lateral 8, HOLD on loss and
HOLD on the first reacquired observation. Exercise: insert a clipped
target, late sample and near target; verify zero commands.
Compare against Lab 14 fixed-bin advice.
