# Lab 11 — Target area and stop decisions

Coverage = 100 × selected target pixels / total frame pixels. Do not divide by image channels or count all yellow distractors as the chosen target. Coverage is an apparent-size cue, not a measured distance or obstacle clearance. A clipped or absent target means HOLD, otherwise coverage >=30% means STOP, else APPROACH. These are offline advisory labels only.

## Run from project root
Install `python -m pip install -e ".[vision,dev]"` and build native vision with `-DDRONEVISION_CAMERA=ON`.
```sh
python -m dronevision.target_demo --scene near --output target-output
./build-camera/target_demo near target-output-cpp
```
On Windows use the executable in the Release directory with the Visual Studio generator. The shared demo writes raw, cleaned and annotated PNGs plus JSON. No aircraft or GUI required. A student photograph can be supplied using Python --image or the C++ first positional argument instead of a scene name.

## Experiment
Run far, near, clipped and lost. Expected decisions APPROACH, STOP, HOLD, HOLD. Try a 4% stop threshold on the far target.

## Assignment
Implement advisory decision for valid coverage in 0..100; use HOLD for absent or clipped targets. See solution.py and solution.cpp after trying independently.
Acceptance: 4 -> APPROACH; 30 -> STOP; absent or clipped -> HOLD.
Reference: src/dronevision/target.py and cpp/src/target.cpp.
