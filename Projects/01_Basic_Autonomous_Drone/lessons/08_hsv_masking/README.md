# Lab 08 — HSV masking

Use cv2.inRange / cv::inRange with inclusive HSV bounds. A mask is a two-dimensional uint8 image, where 255 means selected and 0 means background. Default yellow limits are H 22–45, S 120–255, V 100–255; these are starting values, not calibrated tennis-ball thresholds.

## Run from project root
Install `python -m pip install -e ".[vision,dev]"` and build native vision with `-DDRONEVISION_CAMERA=ON`.
```sh
python -m dronevision.target_demo --scene far --output target-output
./build-camera/target_demo far target-output-cpp
```
On Windows use the executable in the Release directory with the Visual Studio generator. The shared demo writes raw, cleaned and annotated PNGs plus JSON. No aircraft or GUI required. A student photograph can be supplied using Python --image or the C++ first positional argument instead of a scene name.

## Experiment
The far scene contains 401 yellow pixels, including one noise pixel. Change the lower saturation to 255 and then change the hue interval to 50–70; predict the count.

## Assignment
Implement inclusive per-pixel thresholding. See solution.py and solution.cpp after trying independently.
Acceptance: (30,255,255) is true; (60,255,255) is false.
Reference: src/dronevision/target.py and cpp/src/target.cpp.
