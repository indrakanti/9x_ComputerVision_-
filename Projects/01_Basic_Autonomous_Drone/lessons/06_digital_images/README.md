# Lab 06 — Digital images and pixels

A color image is a grid of numbers. Each pixel has three 8-bit channels (0–255).
OpenCV normally stores color as BGR, not RGB. Python indexes image[y, x, channel];
C++ uses Mat::at<Vec3b>(y, x). Coordinates start at the top left.
A 640 x 480 BGR frame holds 921600 bytes of pixel data before overhead.

## Run (no drone needed)
Install from the project root with python -m pip install -e ".[vision]".
Run:
```sh
python lessons/06_digital_images/example.py
```
C++: configure with -DDRONEVISION_CAMERA=ON and run vision_demo pixels.
Expected: width 80, height 60; pixel (60,45) is yellow BGR (0,255,255).
Both examples save an enlarged four-patch PNG in the current directory.

## Experiment
Predict the colors of (10,10), (60,10), (10,45), (60,45). Verify using the pixel
function. Resize to 160 x 120; compare storage before and after.
Nearest-neighbor copies pixels and is deliberately chosen for repeatable results.

## Assignment
Complete exercise.py or exercise.cpp: return the byte count for a tightly packed
8-bit BGR image and reject nonpositive dimensions. Compare with the solutions.
Acceptance: 80 x 60 -> 14400; 640 x 480 -> 921600; width 0 -> error.
Reference: cpp/src/vision.cpp and src/dronevision/vision.py.
