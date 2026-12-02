# Lab 10 — Contours and bounding boxes

Contours trace external object boundaries. Use boundingRect for geometry and binary moments of the filled contour intersected with the original mask for pixel count and centroid. For this introductory detector the largest candidate wins; ties use lexicographic bounding-box order. Nested disconnected regions are a known limitation.

## Run from project root
Install `python -m pip install -e ".[vision,dev]"` and build native vision with `-DDRONEVISION_CAMERA=ON`.
```sh
python -m dronevision.target_demo --scene far --output target-output
./build-camera/target_demo far target-output-cpp
```
On Windows use the executable in the Release directory with the Visual Studio generator. The shared demo writes raw, cleaned and annotated PNGs plus JSON. No aircraft or GUI required. A student photograph can be supplied using Python --image or the C++ first positional argument instead of a scene name.

## Experiment
Expected box (40,40,20,20), centroid (49.5,49.5), 400 pixels. Add a smaller separate patch and observe which target wins.

## Assignment
Compute the centroid of a filled rectangular pixel region. See solution.py and solution.cpp after trying independently.
Acceptance: (40,40,20,20) -> (49.5,49.5).
Reference: src/dronevision/target.py and cpp/src/target.cpp.
