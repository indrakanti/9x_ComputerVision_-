import numpy as np

from dronevision.motion import track
from dronevision.motion_demo import scene

a, b, _ = scene("translate")
matches = track(a, b)
assert len(matches.before) >= 12
delta = np.median(matches.after - matches.before, axis=0)
assert np.allclose(delta, [5, -3], atol=0.3)
print(matches.detected, len(matches.before), delta)
