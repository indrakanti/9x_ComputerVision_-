# Lab 33 — Landing confirmation and latching

An acknowledgement is not evidence of touchdown. Only a new ground observation after the LAND intent may confirm landing; uncertain commands are never automatically repeated.

Run the offline reference scenario: `python lessons/33_landing/solution.py`.
For C++, build and run `lab_33_landing` and `safety_demo` (see root README), locate rows
`old_ground` and `ground`; expected actions are WAIT and WAIT.
Run `ctest --test-dir build -C Release --output-on-failure` to verify native checks.

Exercise: modify a threshold or fault timestamp in a copy of the demo, predict
the result, then compare the two languages. Restore the original defaults for CI.
No Tello connection is made.
