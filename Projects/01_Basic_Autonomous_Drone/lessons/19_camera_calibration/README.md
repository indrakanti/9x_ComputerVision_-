# Lab 19 — Camera geometry and calibration

A pinhole camera maps a 3D point (X,Y,Z) to pixels u=fx*X/Z+cx and
v=fy*Y/Z+cy before distortion. OpenCV calibrates the intrinsic matrix
and five distortion coefficients from known planar pattern geometry.
The demo projects ten varied views of a 9x6 inner-corner chessboard
with known intrinsics, then recovers them. Expected focal lengths:
600 px +/-2; RMS reprojection error <0.01 px on the synthetic data.

Install `python -m pip install -e ".[vision,dev]"` from the project root;
for C++ enable DRONEVISION_CAMERA with OpenCV calib3d and aruco.
Run `python -m dronevision.marker_demo calibration-demo` or
`build-camera/marker_demo calibration-demo` (Windows: Release directory).

## Actual calibration
Print a 10x7-square chessboard (9x6 inner corners), measure one square
in meters, and capture at least eight **different** grounded views
at the video resolution you will use (vary distance, tilt and position).
Use explicit paths, e.g.:
```
python -m dronevision.marker_demo calibrate camera.yml 0.025 view01.jpg view02.jpg ...
marker_demo calibrate camera.yml 0.025 view01.jpg view02.jpg ...
```
Replace the ellipsis with the remaining image paths. The program rejects
mixed resolutions and requires eight successful detections. Inspect
calibration RMS and independently validate on held-out views. A low RMS
alone does not certify calibration; avoid repeated nearly identical views.
The synthetic camera is not Tello calibration.

Exercise: vary one synthetic focal length and recover it; explain
why images cannot be resized without corresponding intrinsic scaling.
Reference: solution.py and solution.cpp.
