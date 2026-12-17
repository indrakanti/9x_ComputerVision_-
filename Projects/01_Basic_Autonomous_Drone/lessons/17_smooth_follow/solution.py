from dronevision.follow import Observation
from dronevision.pid import SmoothFollower

follower = SmoothFollower()
right = Observation(80, 100, 5)
for frame in (right, right, None, right):
    print(follower.update(frame, 0.1))
