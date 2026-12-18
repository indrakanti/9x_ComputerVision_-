# Basic Project 01 — Autonomous Drone
A self-contained student training project using Python, OpenCV and DJI Tello. No other course modules are prerequisites.

## Setup (Python 3.11)
From this project directory:
```sh
python -m venv .venv
```
Activate with `.venv\Scripts\activate` on Windows CMD or `source .venv/bin/activate` on Linux/macOS.
```sh
python -m pip install -e ".[dev]"
python -m pytest
python -m dronevision
python -m build
```
Labs 01–04 work without a drone. Lab 05 uses a synthetic image by default. Install optional camera and Tello dependencies with `python -m pip install -e ".[hardware]"`.
On Windows, download the `drone-source` artifact from a successful Drone Project CI run and extract its tar.gz if full Git checkout fails due to legacy filenames.

## Independent C++17 build
From the project directory, with CMake and a C++17 compiler (Visual Studio Build Tools on Windows or GCC/Clang on Linux):
```sh
cmake -S . -B build
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
```
Run `build/drone_demo` and `build/drone_udp` on Linux, or `build/Release/drone_demo.exe` and `build/Release/drone_udp.exe` with the Visual Studio generator.
Native Tello transport is now available. Run `tello_demo` with no arguments for help, or
`tello_demo --battery` for a grounded hardware check after connecting to Tello Wi-Fi.
Only in a supervised clear flight area use `--supervised-flight`.
For OpenCV camera support install OpenCV development libraries (Ubuntu: `sudo apt install libopencv-dev`; Windows: provide an OpenCV CMake package with FFmpeg and GUI support), then:
```sh
cmake -S . -B build-camera -DDRONEVISION_CAMERA=ON
cmake --build build-camera --config Release
ctest --test-dir build-camera -C Release --output-on-failure
```
Run `camera_demo` for synthetic preview or `camera_demo --real` for a grounded Tello preview.
Hardware transport and live video are unvalidated; use the mock and synthetic tests first.
UDP request/reply uses fresh ephemeral source ports, no retries for movement, and bounded response waits. Tello firmware compatibility with this strategy must be checked on hardware.
Python and C++ tracks are independently buildable. See [capstone acceptance plan](CAPSTONE.md).

## Curriculum
See [course roadmap](COURSE.md) and [Lab 01](lessons/01_python/README.md).
- [Lab 02 — Flight axes](lessons/02_drone_axes/README.md)
- [Lab 03 — UDP](lessons/03_udp/README.md)
- [Lab 04 — First flight](lessons/04_first_flight/README.md)
- [Lab 05 — Camera preview](lessons/05_camera/README.md)

- [Lab 06 — Digital images](lessons/06_digital_images/README.md)
- [Lab 07 — Color spaces](lessons/07_color_spaces/README.md)

- [Lab 08 — HSV masking](lessons/08_hsv_masking/README.md)
- [Lab 09 — Morphology](lessons/09_morphology/README.md)
- [Lab 10 — Contours](lessons/10_contours/README.md)
- [Lab 11 — Target area](lessons/11_target_area/README.md)

- [Lab 12 — Three-segment steering](lessons/12_three_bins/README.md)
- [Lab 13 — Centroid and RC advice](lessons/13_centroid_rc/README.md)
- [Lab 14 — Feedback and target loss](lessons/14_feedback/README.md)

- [Lab 15 — Proportional steering](lessons/15_proportional/README.md)
- [Lab 16 — PID control and tuning](lessons/16_pid/README.md)
- [Lab 17 — Smooth target following](lessons/17_smooth_follow/README.md)
- [Lab 18 — Closed-loop evaluation](lessons/18_control_metrics/README.md)

- [Lab 19 — Camera geometry and calibration](lessons/19_camera_calibration/README.md)
- [Lab 20 — ArUco marker detection](lessons/20_aruco/README.md)
- [Lab 21 — Metric marker pose](lessons/21_marker_pose/README.md)
- [Lab 22 — Marker-guided navigation advice](lessons/22_marker_navigation/README.md)

- [Lab 23 — Sparse optical flow](lessons/23_optical_flow/README.md)
- [Lab 24 — Robust visual motion](lessons/24_visual_motion/README.md)
- [Lab 25 — Barrier cues](lessons/25_barrier_cues/README.md)
- [Lab 26 — Perception health](lessons/26_perception_health/README.md)

- [Lab 27 — Mission state machine](lessons/27_mission_state/README.md)
- [Lab 28 — Ordered landmark routes](lessons/28_landmark_route/README.md)
- [Lab 29 — Target loss and reacquisition](lessons/29_reacquisition/README.md)
- [Lab 30 — Integrated vision replay](lessons/30_mission_replay/README.md)

Run `python -m dronevision.mission_demo configs/practice_route.txt` or
`build/mission_demo configs/practice_route.txt` for offline mission traces.
With OpenCV, run `python -m dronevision.mission_vision_demo` or
`build-camera/mission_vision_demo` to replay a generated-image course.
The route is educational, not official Robofest layout. LAND_REQUEST is
an intent, not a landing command. Battery/link supervision and live
actuation remain future work.

Run `python -m dronevision.motion_demo` or `build-camera/motion_demo` for
eight offline motion/hazard scenarios. Pass two image paths and an output
PNG to visualize accepted flow vectors. OBSERVE means no modeled warning,
not obstacle clearance. Native OpenCV also requires the video component.

Run `python -m dronevision.marker_demo demo` or `build-camera/marker_demo demo`.
These replay eight synthetic scenes. See Lab 19 for a shared OpenCV YAML
calibration file and Lab 22 for actual offline image input. Native OpenCV
must include calib3d and aruco (on Ubuntu, install libopencv-dev).
No physical Tello intrinsics are assumed.

Run `python -m dronevision.pid_demo > pid-python.csv` or
`build/pid_demo > pid-cpp.csv` to compare P/PID numerical traces plus
loss/stop replay. All controller advice is offline only.

Run `python -m dronevision.follow_demo` or `build/follow_demo` for a toy feedback simulation and target-loss replay. With vision installed, `python -m dronevision.follow_vision_demo` or `build-camera/follow_vision_demo` runs the detector-to-controller pipeline on generated frames. On Windows use the Release executable directory when applicable. All outputs are advisory; no drone connection is made.

Run the integrated offline detector with `python -m dronevision.target_demo --scene far` or `target_demo far target-output-cpp` after enabling the native camera build. The labels HOLD, STOP and APPROACH are advisory, never aircraft commands.

For offline Python vision labs install `python -m pip install -e ".[vision,dev]"`.
For native vision build with `-DDRONEVISION_CAMERA=ON` and run `vision_demo pixels` or `vision_demo colors`.
No drone or GUI is needed for these examples.

## Flight supervisor (labs 31–34)
Run `python -m dronevision.safety_demo` or `build/safety_demo` (Windows: `build/Release/safety_demo.exe`). Both produce the same 28-row simulated fault trace. CI verifies native/Python parity and acceptance tests without drone hardware. Study the preflight, bounded RC, stale video, lost link, low battery, and landing cases. See [CAPSTONE.md](CAPSTONE.md) for the integration contract.

## Integrated capstone (labs 35–37)

First run the offline generated-image practice course:

```bash
python -m pip install -e ".[vision,dev]"
python -m dronevision.capstone_replay
cmake -S . -B build-camera -DDRONEVISION_CAMERA=ON
cmake --build build-camera --config Release
ctest --test-dir build-camera -C Release --output-on-failure
```

Run `build-camera/capstone_replay` (Windows: `build-camera/Release/capstone_replay.exe`)
for the C++ equivalent. The course records commands without transmitting them.
The red barrier example aborts and requests landing.

The opt-in live host supports either the Python engine or the full native OpenCV,
mission and safety engine through a local binary worker. See [LIVE.md](LIVE.md)
before attempting supervised hardware commissioning. No physical flight has been
validated; passing CI is not permission to fly.

## Safety
Use propeller guards and an adult-supervised clear indoor flight area. Never run flight code near people. Test perception and control offline first. A zero velocity command is not a guaranteed collision avoidance mechanism.


## DroneQuest 2027 Follow-the-Leader track (labs 38–40)

The fixed-waypoint capstone is a training lab, not the competition task.
Use the configurable leader target and practice finish signal:

```bash
python -m dronevision.leader_replay --profile configs/leader_practice.txt
python -m dronevision.leader_benchmark --profile configs/leader_practice.txt
```

Both languages implement the continuous follower. The native OpenCV build includes
`leader_worker`; the Python host can run it in **supervised practice only**.
See [COMPETITION.md](COMPETITION.md) for the rules mapping, score calculator,
workshop instructions and outstanding prerequisites for a competition run.

## Hands-off candidate and qualification

See [HANDS_OFF.md](HANDS_OFF.md) for the experimental one-start execution path,
independent-of-ACK observer and actual physical-evidence gates. No qualification
data ships with the project; live hands-off flight is blocked by default.

