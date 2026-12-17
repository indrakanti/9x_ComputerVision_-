from dronevision.mission_vision_demo import replay

nominal, hazard = replay(), replay(True)
assert nominal[-1].state == "COMPLETE" and hazard[-1].state == "ABORTED"
print(nominal[-1], hazard[-1])
