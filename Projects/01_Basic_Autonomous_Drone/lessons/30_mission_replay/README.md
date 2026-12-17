# Lab 30 — Integrated vision-to-mission replay

Earlier perception modules now generate typed evidence for the expected
landmark. A marker arrival requires a valid calibrated pose, optical depth
<=0.35 m and both horizontal and vertical alignment. Yellow arrival
requires an unclipped centered target and >=30% image coverage. Coverage
is not physical range. Motion/red warnings override target advice.
The mission then checks frame age and sequence, order and confirmation.

Run `python -m dronevision.mission_vision_demo` or
`build-camera/mission_vision_demo` (requires vision/OpenCV).
The staged, synthetic images should produce a three-landmark COMPLETE
with LAND_REQUEST, and a separate red-barrier ABORTED case.
Stable image pairs deliberately isolate each stage; this is not a
simulated physical trajectory or live flight.
Reference solutions run the same integrated replay. Exercise: remove
or swap a marker, move the yellow target away from center, add a red
barrier; inspect HOLD/ABORTED. Full PID actuation, battery/link/landing
supervision and actual Tello source integration are still pending.
