# Lab 26 — Perception health and failure detection

FrameGate is camera-independent. Validate strictly increasing sequence
and capture time, nondecreasing evaluation time, finite timestamps,
no future capture, and age <=0.25 seconds. Reject without advancing
the last accepted record. Reset only at an explicit new session.
Timestamps must share the local monotonic clock; decoder receipt time
does not establish camera capture time. Hardware video freshness
and end-to-end watchdog integration remain future work.

Combine fresh metadata, red warning and confident motion. Stale,
invalid or unconfident data yields HOLD, except a fresh red cue can
request STOP_RED regardless of motion confidence. None of these
advisory outputs authorizes actual motion.

Run solution.py or the built lab_26_perception_health. Expected acceptance:
true, false (duplicate), false (stale), true (new fresh frame).
Run the motion demo's stale, blank and local scenes; all HOLD.
Exercise: inject out-of-order IDs, future timestamps, NaN, delayed
frames and a metadata reset. Run unit tests and verify failure outcomes.
