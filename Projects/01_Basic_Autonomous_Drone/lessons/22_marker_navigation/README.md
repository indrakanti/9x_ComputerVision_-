# Lab 22 — Marker-guided navigation advice

Select exactly one expected marker ID. HOLD on missing, duplicate,
invalid or clipped target pose. STOP at Z <= 0.35 m; HOLD outside the
vertical alignment band; otherwise advise LEFT or RIGHT using X/Z
and an angular deadband of +/-0.08 (ratio, not degrees). If centered,
advise APPROACH. All labels are offline only, not aircraft commands.

Run the demo in both languages. Expected eight-scene outputs:
LEFT, APPROACH, RIGHT, STOP, HOLD, HOLD, HOLD, HOLD.
For an actual still photo at the calibration resolution:
```
python -m dronevision.marker_demo image camera.yml photo.jpg 7 0.12
marker_demo image camera.yml photo.jpg 7 0.12
```
Use the measured black square size, not a nominal paper size.
The example distances and thresholds are educational tuning defaults.
A single camera cannot guarantee barrier clearance, and frame freshness,
landing logic, and physical camera mounting calibration are not handled.

Exercise: generate a different ID, then choose that ID in the image
command. Verify wrong ID and duplicate ID do not authorize motion.
Run the solutions and parity tests before attempting the later mission lab.
