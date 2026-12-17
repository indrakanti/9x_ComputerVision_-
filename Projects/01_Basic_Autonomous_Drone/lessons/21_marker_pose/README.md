# Lab 21 — Marker pose in meters

Given four corresponding image and object points, calibrated intrinsics,
distortion and the measured black marker side, solvePnP estimates
rotation (Rodrigues vector) and translation from marker to camera.
Camera +X right, +Y down, +Z forward; marker origin is the square center.
Object corners are ordered top-left, top-right, bottom-right, bottom-left
with marker +Y down. Translation is in meters because object points are.
Check positive depth, convexity, edge clipping and RMS reprojection
error <=2 px. A planar square can have ambiguous pose; low reprojection
error alone is not a guarantee of accurate 3D position or clearance.

Run `python -m dronevision.marker_demo demo` or `marker_demo demo`.
The center scene uses a 120-pixel marker with 0.12 m side and 600 px
focal length; expected optical depth about 0.605 m.
Exercise: double the assumed side length and compare estimated depth.
The solutions run a calibrated synthetic pose recovery test.
