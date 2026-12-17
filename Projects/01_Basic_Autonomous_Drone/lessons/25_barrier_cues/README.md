# Lab 25 — Barrier cues and warning logic

This lab uses two deliberately limited cues: red training-paper
coverage in the central 50% width/height corridor, and global
image expansion. Red hue wraps around the OpenCV HSV interval,
so combine masks H=0..10 and H=170..179. Red fraction >=15%
requests STOP_RED, and confident frame-pair scale >=1.06 requests
STOP_EXPANSION. These are teaching defaults, not competition rules
or certified obstacle detectors. Scale depends on frame interval.
A red object is not necessarily an obstacle; a real obstacle may be
any color, glass, textureless or outside the central corridor.
Global expansion can also arise from zoom or moving objects.

Run the demo; move red paper from center to side and compare results.
Reference solution predicts 8000/19200 = 0.4167 for the red rectangle.
OBSERVE is not a clearance signal and must never authorize flight alone.
No depth, time-to-collision or collision avoidance guarantee is provided.
