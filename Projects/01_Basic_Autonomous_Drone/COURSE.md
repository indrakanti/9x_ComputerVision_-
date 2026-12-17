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

## Dual-language track
Python is the beginner track; C++17 is the engineering track. Both will implement applicable algorithms and converge on independent capstone applications. Stage 1 native coverage includes target percentage, mock flight and local UDP. Native command transport and optional OpenCV grounded camera preview are implemented; actual hardware validation remains outstanding. See [capstone acceptance plan](CAPSTONE.md).

Stage 2 labs 06–07 are implemented in both languages: image layout, pixel indexing, resizing, RGB, grayscale and HSV. Labs 08–11 implement color masking, morphology, contour localization and advisory coverage-based decisions. Real-world lighting calibration, distractor rejection and closed-loop control remain outstanding.

Stage 3 labs 12–14 implement three bins, normalized centroid error, bounded RC-style advice, confirmation and target-loss handling, with a toy feedback model and a detector-to-controller frame replay. Labs 15–18 implement bounded P/PID control, conditional anti-windup, slew-limited following advice and deterministic control metrics. Frame freshness and real flight integration remain planned.

Stage 4 labs 19–22 cover calibration, ArUco detection and generation, metric pose estimation and marker-navigation advice on synthetic scenes and calibrated still images. Labs 23–26 add sparse optical flow, robust similarity motion, limited colored barrier/expansion cues and metadata freshness checks. General obstacle detection, AI, physical Tello validation and mission/safety integration remain planned.

Stage 5 labs 27–30 implement ordered mission planning, configuration, bounded acquisition/recovery, arrival confirmation, deadlines and a generated-image vision-to-mission replay. Labs 31–34 add an independent dual-language flight-intent supervisor, preflight permissions, bounded RC, watchdogs, landing confirmation and fault injection. Labs 35–37 integrate image perception, mission, supervisor and a command adapter; a supervised opt-in Tello host supports Python and C++ engines. Final competition configuration and physical hardware validation remain outstanding.

Stage 6 labs 38–40 add configurable Follow-the-Leader control, a practice visual finish protocol, deterministic evaluation and competition commissioning. The official event mode is not yet cleared for flight: the actual target and protocols, hands-off flight-state observation and field validation are outstanding.

Stage 6 final acceptance extension: hands-off session orchestration, conservative
SDK-state observation, raw trace capture and physical-evidence validation.
The hands-off host is experimental and blocked without reviewed measured evidence.
