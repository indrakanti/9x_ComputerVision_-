from dronevision.motion import estimate_motion
from dronevision.motion_demo import scene

a, b, _ = scene("expand")
m = estimate_motion(a, b)
assert m.confident and abs(m.scale - 1.1) < 0.02
print(m)
