# Lab 16 — PID and tuning

u = Kp*e + Ki*I + Kd*D; I accumulates e*dt; D is the change in error
divided by dt. The first derivative sample is zero. Valid sample intervals
are 0.01–0.25 seconds. An out-of-range interval resets state and is rejected.

The controller limits I and output, and disables further integration
when the candidate output is saturated in the same direction as the
error (conditional anti-windup). Derivative noise amplification remains
a limitation; these gains are not flight-tuned.

Run `python lessons/16_pid/solution.py` or the built native
`lab_16_pid`. For gains 10,2,1 and dt=0.1, errors 0.5 then 0.4 give
5.1 then 3.18. Reset and try 0.4 again (4.08).
Exercise: remove the I term, then the D term, and explain the change.
Feed invalid dt and check that state is reset. Run the PID unit tests.
