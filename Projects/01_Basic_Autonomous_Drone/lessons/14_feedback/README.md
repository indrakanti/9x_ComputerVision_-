# Lab 14 — Feedback and target loss

Observe -> detect -> decide -> apply to toy model -> observe again.
The model changes the apparent x position and coverage in response to advice;
it is not aircraft physics. Two consecutive matching requests are required
before nonzero advice. On missing, clipped or invalid targets, HOLD immediately
and reset the confirmation counter. At or above 30% valid coverage, STOP
immediately. Coverage does not establish real distance.

## Experiment
Run the Lab 12 demo. Both initial positions must converge to STOP.
The final replay should produce:
HOLD, RIGHT, HOLD, HOLD, RIGHT, HOLD, FORWARD, HOLD, STOP.
The vision demo must reproduce the same replay from synthetic images.

## Assignment
Change confirmation count to 3; demonstrate loss resets the count.
Use the reference solution to verify the sequence. Run
`python -m pytest` and CTest. Explain why stale repeated frames could
defeat frame-count confirmation; timestamp checks will be added before
live motion is enabled.
