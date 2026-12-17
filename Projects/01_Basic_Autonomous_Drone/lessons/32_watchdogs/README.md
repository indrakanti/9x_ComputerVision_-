# Lab 32 — Battery, video and link watchdogs

A missing or duplicate video frame causes HOLD. Persistent loss requests LAND. Link loss cannot guarantee delivery, so the supervisor requests operator intervention and can issue LAND only when the link returns and landing area is approved.

Run the offline reference scenario: `python lessons/32_watchdogs/solution.py`.
For C++, build and run `lab_32_watchdogs` and `safety_demo` (see root README), locate rows
`frame_hold` and `frame_land`; expected actions are HOLD and LAND.
Run `ctest --test-dir build -C Release --output-on-failure` to verify native checks.

Exercise: modify a threshold or fault timestamp in a copy of the demo, predict
the result, then compare the two languages. Restore the original defaults for CI.
No Tello connection is made.
