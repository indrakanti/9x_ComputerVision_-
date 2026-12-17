# Lab 24 — Robust image motion estimation

Fit a partial affine (similarity) transform to the tracked feature
pairs using RANSAC. Estimate image-center displacement and uniform
scale. Require >=12 matches, >=50% forward/backward track retention,
>=75% RANSAC inliers and feature support in at least three quadrants.
These are engineering heuristics, not calibrated probabilities.

Run the motion demo. Expected translate: dx~5, dy~-3, scale~1.
Expected expand: dx~0, dy~0, scale~1.10. Blank or localized features
must be rejected. In the reference solutions, recover the scale
from the expanding image. Experiment with different expansion rates.
Rotation, zoom, scene motion, parallax and lighting may invalidate
a similarity model. Monocular flow does not recover absolute distance
or vehicle displacement without additional assumptions/measurements.
