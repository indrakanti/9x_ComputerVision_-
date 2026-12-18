# Lab 34 — Fault injection and cross-language parity

A transport failure inhibits flight motion. While a landing is already requested,
alert the operator (LANDING / OPERATOR_REQUIRED) and continue bounded independent
ground monitoring, without retrying the command. A fresh ground observation can
confirm LANDED even if an ACK failed. With no valid confirmation before the
exclusive deadline, latch FAULT. Neither an alert nor an ACK is evidence of
physical safety. The operator must follow the approved recovery procedure.

Run the offline reference scenario: `python lessons/34_fault_injection/solution.py`.
For C++, build and run `lab_34_fault_injection` and `safety_demo` (see root README).
Locate rows `transport_fault`, `transport_ground` and `land_timeout`; expected
state/action pairs are LANDING/OPERATOR_REQUIRED, LANDED/WAIT and
FAULT/OPERATOR_REQUIRED respectively.
Run `ctest --test-dir build -C Release --output-on-failure` to verify native checks.

Exercise: modify a threshold or fault timestamp in a copy of the demo, predict
the result, then compare the two languages. Restore the original defaults for CI.
No Tello connection is made. Simulated traces are not physical qualification.
