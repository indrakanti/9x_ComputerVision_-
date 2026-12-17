from dronevision.marker_demo import scene
from dronevision.markers import detect_markers, estimate_pose, synthetic_camera

marker = detect_markers(scene("center"))[0]
pose = estimate_pose(marker, synthetic_camera(), 0.12)
assert pose is not None and abs(pose.translation[2] - 0.6) < 0.02
print(pose.translation, pose.rms_px)
