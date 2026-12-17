from dronevision.mission import Evidence, Mission, Sample, Waypoint

w = Waypoint("yellow")
m = Mission((w,))
m.start(0)
for i in range(1, 6):
    sample = Sample(i, i/10, "OBSERVE", Evidence(w, "APPROACH")) if i != 3 else None
    decision = m.update(i/10+0.01, sample)
    print(decision.state, decision.action)
assert decision.state == "TRACK"
