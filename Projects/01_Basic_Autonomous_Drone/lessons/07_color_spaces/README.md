# Lab 07 — BGR, RGB, grayscale and HSV
RGB and BGR differ only in channel order. Grayscale approximates brightness
using 0.299 R + 0.587 G + 0.114 B. HSV separates hue (color family),
saturation (color strength) and value (maximum channel brightness).
OpenCV uint8 HSV uses H=0..179, S=0..255, V=0..255; hue is circular.
Yellow BGR (0,255,255) maps to HSV (30,255,255).
Black has zero saturation and value; its assigned hue is not meaningful.

## Run
```sh
python lessons/07_color_spaces/example.py
```
C++: run vision_demo colors after building with DRONEVISION_CAMERA=ON.
Both save gray.png and hsv_channels.png (H, S, V panels in order).
Hue is scaled for visibility only in the saved panel; actual HSV stays unscaled.

## Experiment and assignment
Change the yellow patch to a darker yellow (0,128,128), predict HSV, then test.
Complete exercise.py or exercise.cpp: classify a single HSV pixel as yellow
when H is 22..45, S >=120 and V >=100. Compare with solution files.
Acceptance: (30,255,255) true, (30,50,255) false, (60,255,255) false.
This is a single-pixel exercise, not a flight decision; full masks come next.
