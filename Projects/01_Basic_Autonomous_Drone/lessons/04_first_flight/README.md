# Lab 04 — First flight
Run offline first:
```sh
python lessons/04_first_flight/example.py
```
Expected: connect, takeoff, forward 50, land, end.
For hardware install the hardware extra from the project root:
```sh
python -m pip install -e ".[hardware]"
python lessons/04_first_flight/example.py --real
```
Only with adult supervision, guards, clear indoor space and a tested manual
recovery plan. Connect to Tello Wi-Fi first. No people in the flight area.
The 30% battery threshold is a classroom policy, not a safety guarantee.
Landing in finally is best effort; radio loss or battery failure can prevent it.
Exercise: try --distance 20 offline, then invalid --distance 10.
Solution: the first succeeds and the second raises ValueError before connection.

## C++ track (offline only)
Build from the project root using the README commands and run `drone_demo` (optionally pass distance and battery as positional arguments). Source: [demo.cpp](../../cpp/examples/demo.cpp). The executable prints one command per line. Try `drone_demo 20 80` and `drone_demo 10 80`; the second returns nonzero before connecting. Native real flight is not implemented yet.
