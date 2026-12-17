from dronevision.pid import PID, Gains

controller = PID(Gains(10, 2, 1, 100))
print(controller.step(0.5, 0.1))
print(controller.step(0.4, 0.1))
controller.reset()
print(controller.step(0.4, 0.1))
