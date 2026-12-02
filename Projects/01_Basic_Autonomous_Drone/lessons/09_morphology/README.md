# Lab 09 — Noise filtering and morphology

Erosion shrinks foreground; dilation grows it. Opening (erosion then dilation) removes small isolated foreground; closing (dilation then erosion) fills small gaps. Use a 3x3 rectangular kernel. Large kernels can erase small targets or join objects.

## Run from project root
Install `python -m pip install -e ".[vision,dev]"` and build native vision with `-DDRONEVISION_CAMERA=ON`.
```sh
python -m dronevision.target_demo --scene far --output target-output
./build-camera/target_demo far target-output-cpp
```
On Windows use the executable in the Release directory with the Visual Studio generator. The shared demo writes raw, cleaned and annotated PNGs plus JSON. No aircraft or GUI required. A student photograph can be supplied using Python --image or the C++ first positional argument instead of a scene name.

## Experiment
Compare raw.png and clean.png: 401 pixels become 400. Try kernel sizes 1, 3 and 5; inspect target edges.

## Assignment
Implement a valid kernel-size check. See solution.py and solution.cpp after trying independently.
Acceptance: 1 and 3 are valid; 0, 2 and 33 are invalid.
Reference: src/dronevision/target.py and cpp/src/target.cpp.
