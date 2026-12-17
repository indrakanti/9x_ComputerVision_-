# Lab 23 — Sparse optical flow

Shi–Tomasi corners identify local image neighborhoods that can be tracked.
Pyramidal Lucas–Kanade estimates corresponding pixels in the second
frame. Track back to the first frame and reject round-trip error >1 px,
failed status and points outside the image. The remaining correspondences
are apparent 2D image motion, not measured drone velocity.

From the project root install `python -m pip install -e ".[vision,dev]"`
or build with `-DDRONEVISION_CAMERA=ON` and OpenCV video.
Run `python -m dronevision.motion_demo` or `build-camera/motion_demo`.
Windows Visual Studio builds place executables in Release.

To inspect your recorded pair, run:
```
python -m dronevision.motion_demo previous.jpg current.jpg overlay.png
motion_demo previous.jpg current.jpg overlay.png
```
Both save green flow arrows. File replay deliberately reports HOLD because
capture timestamps are unknown. The sample is offline.

Assignment: change the synthetic translation from (+5,-3) to (+8,+2).
Use solution.py/solution.cpp to inspect accepted tracks and median motion.
Expected original shift: about +5,-3 px. Try blank and blurred frames.
