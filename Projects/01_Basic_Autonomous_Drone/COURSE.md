# Course roadmap
Each lab includes theory, runnable example, exercise, reference solution and an acceptance test.

| Stage | Planned lessons | Outcome |
|---|---|---|
| 1 | Python, flight axes, UDP, first flight, streaming | Connect and observe |
| 2 | Pixels, HSV, masking, filtering, contours, target area | Detect target |
| 3 | Three bins, centroid, RC, P, PID, following | Closed-loop control |
| 4 | Geometry, calibration, ArUco, pose, optical flow, AI | Advanced perception |
| 5 | Landmarks, barriers, lost target, state machine, safety | Autonomous mission |
| 6 | Integration, DroneQuest | Configurable capstone |

Stage 1 (labs 01–05) is implemented. The mock records commands; it is not a physics simulator. Physical flight and camera validation are outstanding. Hardware acceptance and competition rules verification are future work. A monocular camera alone cannot guarantee obstacle clearance.
