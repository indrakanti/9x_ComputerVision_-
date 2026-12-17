from dronevision.motion import Motion, barrier_fraction, perception_advice
from dronevision.motion_demo import scene

_, b, _ = scene("red")
red = barrier_fraction(b)
assert abs(red - 8000 / 19200) < 1e-6
assert perception_advice(True, Motion(), red) == "STOP_RED"
print(red)
