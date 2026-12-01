# Lab 05 — Camera streaming
Install the hardware extra before running this grounded camera experiment.
Keep the drone on the ground, with propellers stationary.
```sh
python -m pip install -e ".[hardware]"
python lessons/05_camera/example.py
python lessons/05_camera/example.py --real
```
The default shows a synthetic BGR image; --real opens the Tello stream.
Press q or Escape to exit. The preview stops after 30 seconds and does not fly.
DJITelloPy 2.5.0 decodes RGB frames; convert to OpenCV BGR before displaying.
Exercise: resize the preview to 320 x 240. Solution: change cv2.resize dimensions.
Never use this preview as a flight controller: freshness is not validated.

## C++ track
Configure with `-DDRONEVISION_CAMERA=ON` as documented in the project README. Run the
`camera_demo` executable for a synthetic yellow target, or explicitly pass `--real` for a
grounded live camera. OpenCV must have an FFmpeg backend. The preview uses BGR pixels.
Exercise: change synthetic target radius and observe the result. Reference: `cpp/src/camera.cpp`.
The headless test checks dimensions and known pixels without a GUI or drone.
Frame freshness, buffering and physical video operation still require validation.
