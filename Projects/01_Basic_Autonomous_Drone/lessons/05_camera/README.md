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
