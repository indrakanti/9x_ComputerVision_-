from dronevision.markers import synthetic_calibration

camera, rms = synthetic_calibration()
assert abs(camera.matrix[0, 0] - 600) < 2 and rms < 0.01
print(camera.matrix, rms)
