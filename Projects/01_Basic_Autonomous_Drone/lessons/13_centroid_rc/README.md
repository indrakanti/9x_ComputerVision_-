# Lab 13 — Centroid error and RC advice

Normalized horizontal error e = 2(x + 0.5)/W - 1 is resolution-independent.
Negative means left; positive means right. The three-bin controller uses
fixed lateral or forward advice of magnitude 15 (RC-style integer units,
not a calibrated speed); vertical and yaw are not used. No transport calls
are made. Hold or stop means both components are zero.

## Experiment
Run the Python or C++ example from Lab 12. Also install `.[vision]` and
run `python -m dronevision.follow_vision_demo`, or enable the CMake
DRONEVISION_CAMERA option and run `build-camera/follow_vision_demo`.
The latter examples detect actual colored rectangles in generated frames.

## Assignment
Use the reference solution to compute and print the error for x=0,4,8
in a 9-pixel image. Expect -8/9, 0, +8/9. Try doubling the resolution
while keeping the same normalized centroid. Explain why a zero command
does not guarantee collision avoidance.
