# Lab 28 — Ordered landmark route

The shared text configuration `configs/practice_route.txt` defines the
educational sequence marker 7 -> yellow -> marker 8. One landmark per
line, syntax `marker ID` (0..49) or `yellow`. Blank lines and comments
after # are allowed. Routes must contain 1–32 unique landmarks; repeated
IDs are deliberately rejected in this introductory planner.

Run the Python or C++ mission demo with the route file path:
```
python -m dronevision.mission_demo configs/practice_route.txt
build/mission_demo configs/practice_route.txt
```
The input file is a practice route, NOT the official DroneQuest course.
Exercise: reorder entries, introduce unknown IDs, empty and duplicate
routes; verify malformed configuration fails before motion intent.
The solutions parse and print the configured route.
