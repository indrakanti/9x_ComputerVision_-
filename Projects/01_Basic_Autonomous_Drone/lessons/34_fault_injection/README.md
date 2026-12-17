# Lab 34 — Fault injection and cross-language parity

A transport failure or deadline produces a latched FAULT. An operator must regain control using the approved procedure. A simulated fault trace must never be used as proof of physical flight safety.

Run the offline reference scenario: `python lessons/34_fault_injection/solution.py`.
For C++, build and run `lab_34_fault_injection` and `safety_demo` (see root README), locate rows
`transport_fault` and `land_timeout`; expected actions are OPERATOR_REQUIRED and OPERATOR_REQUIRED.
Run `ctest --test-dir build -C Release --output-on-failure` to verify native checks.

Exercise: modify a threshold or fault timestamp in a copy of the demo, predict
the result, then compare the two languages. Restore the original defaults for CI.
No Tello connection is made.
