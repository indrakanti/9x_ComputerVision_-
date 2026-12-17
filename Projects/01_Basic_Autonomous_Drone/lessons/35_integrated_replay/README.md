# Lab 35 — Integrated replay

Run `python -m dronevision.capstone_replay` and the C++ `capstone_replay` executable.
Trace each perception decision to mission intent and the supervisor's serialized
command. The first route is a staged image sequence, not a flight simulator.
Exercise: inject a red barrier earlier; verify no movement occurs after LAND.
Reference code: `src/dronevision/capstone_replay.py`, `cpp/examples/capstone_replay.cpp`.
