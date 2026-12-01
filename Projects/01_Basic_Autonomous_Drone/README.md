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
The initial lab requires no camera, network or drone. Future hardware labs will have separate dependencies and supervised flight instructions.

## Curriculum
See [course roadmap](COURSE.md) and [Lab 01](lessons/01_python/README.md).
The capstone is planned, not yet implemented.

## Safety
Use propeller guards and an adult-supervised clear indoor flight area. Never run flight code near people. Test perception and control offline first. A zero velocity command is not a guaranteed collision avoidance mechanism.
