from math import sqrt

from dronevision.pid import Gains
from dronevision.pid_demo import simulate

for name, gains in (("P", Gains(30, 0, 0)), ("PID", Gains())):
    errors = [e for e, _ in simulate(gains)]
    rms = sqrt(sum(e * e for e in errors) / len(errors))
    print(name, rms, abs(errors[-1]), max(0, -min(errors)))
