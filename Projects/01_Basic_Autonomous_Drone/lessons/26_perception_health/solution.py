from dronevision.frame_health import FrameGate

gate = FrameGate()
trace = [gate.accept(1, 1, 1.05), gate.accept(1, 1.1, 1.15),
         gate.accept(2, 1.2, 1.6), gate.accept(2, 1.7, 1.75)]
assert trace == [True, False, False, True]
print(trace)
