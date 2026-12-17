from dronevision.mission import Evidence, Mission, Sample, Waypoint

w = Waypoint("marker", 7)
m = Mission((w,))
print(m.start(0))
for i in range(1, 5):
    print(m.update(i/10+0.01, Sample(i, i/10, "OBSERVE", Evidence(w, "ARRIVED"))))
assert m.expected is None
