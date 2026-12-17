# Lab 20 — ArUco detection

A marker encodes a numeric ID inside a square black border. Use
DICT_4X4_50 (IDs 0–49) consistently in generator and detector.
The detector returns IDs and four ordered corners, not absolute distance.

Run `python -m dronevision.marker_demo generate 7 marker7.png`
or `marker_demo generate 7 marker7.png`. The output includes a white margin.
Print at a known physical size, then measure the black outer square
(not the white margin). Do not assume printer scaling is exact.

Run the reference solutions to generate a marker on a white canvas and
recover its ID. Change it to 8; test a blank frame, blur and cropped
markers. Acceptance: clean marker yields ID 7, blank yields no IDs.
