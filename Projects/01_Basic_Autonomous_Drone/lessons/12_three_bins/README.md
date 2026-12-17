# Lab 12 — Three-segment steering

Split the image into three equal-width regions. For a target centroid x in a
frame of width W, use u = (x + 0.5) / W (pixel-center convention).
Left: u < 1/3. Center: 1/3 <= u < 2/3. Right: u >= 2/3.
A target to the left requests left translation; a centered target requests
forward motion. No motion is authorized in this lab.

## Experiment
From the project root, install the package with `python -m pip install -e .`
and run `python -m dronevision.follow_demo`. For C++, build the independent
CMake project and run `build/follow_demo` (Windows: build/Release/follow_demo.exe).
The first two traces start with targets on opposite sides.

## Assignment
Use the reusable bin function in solution.py or solution.cpp after writing
your own implementation. For width 9, indices 0–2, 3–5 and 6–8 must
map to LEFT, CENTER and RIGHT. Test width 1 and fractional centroids.
Run the Python and native follower tests to verify.
