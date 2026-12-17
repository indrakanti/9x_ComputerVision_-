from dronevision.pid import PID, Gains

controller = PID(Gains(30, 0, 0))
for error in (-0.5, 0, 0.5, 1):
    print(controller.step(error, 0.1))
