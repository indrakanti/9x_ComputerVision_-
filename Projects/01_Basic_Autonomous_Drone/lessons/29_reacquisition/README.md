# Lab 29 — Target loss and reacquisition

A missing, wrong, stale, duplicated or unconfident observation resets
confirmation and requests HOLD immediately. If tracking/arrival verification
was active, RECOVER requires two fresh target observations without moving.
The deadline is not extended by isolated good frames. At 3 seconds
(default), abort; waypoint timeout (20 s) and mission timeout (90 s) also
bound waiting. These are training deadlines, not hardware-qualified values.
The scheduler must call update even when no frames arrive.

Run the mission demo. Inspect recovery, wrong-ID, hazard, timeout,
duplicate and invalid-clock rows. The reference solution shows recovery
requires two new valid frames. Exercise: lose one frame during arrival,
then inject duplicates; verify no waypoint advance.
