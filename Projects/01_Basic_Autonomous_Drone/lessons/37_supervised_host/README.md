# Lab 37 — Supervised integration

Read LIVE.md before attempting hardware work. The default replay never connects.
Run `python -m dronevision.capstone_live --help`; inspect how explicit approval,
keyboard input, frame timestamps, telemetry and command deadlines affect decisions.
The native worker reference is `cpp/examples/capstone_worker.cpp`.
Exercise: use generated images and the worker parity script to inspect a mission
abort. Do not test faults by inducing them on a flying aircraft.
