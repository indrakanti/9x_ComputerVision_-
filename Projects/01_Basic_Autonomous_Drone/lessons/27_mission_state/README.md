# Lab 27 — Mission state machine

The mission engine is independent of camera, drone transport and wall clock.
Caller supplies a monotonic time and typed perception evidence. It produces
intent labels, not movement commands. IDLE -> ACQUIRE -> TRACK -> VERIFY ->
ACQUIRE (next waypoint) or COMPLETE. Missing evidence after acquisition
enters RECOVER. Hazard or deadline expiry enters latched ABORTED.
COMPLETE persistently requests LAND_REQUEST as an intent; a later safety
supervisor/transport must decide how to land and confirm landing.

Run `python -m dronevision.mission_demo` or the built `build/mission_demo`
(Windows: build/Release/mission_demo.exe). The reference solution proves a
single marker needs two consecutive acquisition frames then two consecutive
arrival frames. Explain why one detection must not advance the mission.
Exercise: add a state transition assertion and run unit tests.
