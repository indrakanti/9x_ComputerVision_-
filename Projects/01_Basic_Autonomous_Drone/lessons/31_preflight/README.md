# Lab 31 — Preflight checks and bounded motion

Before TAKEOFF, require fresh telemetry, link and a fresh frame, explicit ground observation and operator approval. Learn the difference between a signed RC command and a distance in centimeters.

Run the offline reference scenario: `python lessons/31_preflight/solution.py`.
For C++, build and run `lab_31_preflight` and `safety_demo` (see root README), locate rows
`low_preflight` and `takeoff`; expected actions are WAIT and TAKEOFF.
Run `ctest --test-dir build -C Release --output-on-failure` to verify native checks.

Exercise: modify a threshold or fault timestamp in a copy of the demo, predict
the result, then compare the two languages. Restore the original defaults for CI.
No Tello connection is made.
