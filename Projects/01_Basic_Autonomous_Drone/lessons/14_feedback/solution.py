from dronevision.follow import Follower, Observation

follower = Follower(confirmations=3)
target = Observation(80, 100, 5)
for observation in (target, target, None, target, target, target):
    print(follower.update(observation).action)
