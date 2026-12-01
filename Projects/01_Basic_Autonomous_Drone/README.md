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

## Curriculum
See [course roadmap](COURSE.md) and [Lab 01](lessons/01_python/README.md).
- [Lab 02 — Flight axes](lessons/02_drone_axes/README.md)
- [Lab 03 — UDP](lessons/03_udp/README.md)
- [Lab 04 — First flight](lessons/04_first_flight/README.md)
- [Lab 05 — Camera preview](lessons/05_camera/README.md)

The capstone is planned, not yet implemented.

## Safety
Use propeller guards and an adult-supervised clear indoor flight area. Never run flight code near people. Test perception and control offline first. A zero velocity command is not a guaranteed collision avoidance mechanism.
