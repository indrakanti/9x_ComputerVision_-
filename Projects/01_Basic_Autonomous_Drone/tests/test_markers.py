import pytest

pytest.importorskip("cv2")
np = pytest.importorskip("numpy")


def test_calibration(tmp_path):
    from dronevision.markers import load_camera, save_camera, synthetic_calibration

    camera, rms = synthetic_calibration()
    assert rms < 0.01
    assert camera.matrix[0, 0] == pytest.approx(600, abs=2)
    assert camera.matrix[1, 1] == pytest.approx(600, abs=2)
    path = str(tmp_path / "camera.yml")
    save_camera(path, camera)
    restored = load_camera(path)
    assert np.allclose(restored.matrix, camera.matrix)
    assert restored.width == 640 and restored.height == 480


@pytest.mark.parametrize(("name", "expected"), [
    ("left", "LEFT"), ("center", "APPROACH"), ("right", "RIGHT"),
    ("near", "STOP"), ("wrong", "HOLD"), ("duplicate", "HOLD"),
    ("lost", "HOLD"), ("high", "HOLD"),
])
def test_advice(name, expected):
    from dronevision.marker_demo import scene
    from dronevision.markers import marker_advice, synthetic_camera

    action, pose = marker_advice(scene(name), synthetic_camera())
    assert action == expected
    if name == "center":
        assert pose is not None
        assert pose.translation[2] == pytest.approx(0.6, abs=0.02)
        assert pose.rms_px < 0.01
    if name in ("wrong", "duplicate", "lost"):
        assert pose is None


def test_pose_and_resolution():
    import cv2

    from dronevision.marker_demo import scene
    from dronevision.markers import (
        Marker,
        estimate_pose,
        marker_advice,
        marker_points,
        synthetic_camera,
    )

    camera = synthetic_camera()
    t = np.array([0.05, -0.02, 0.8])
    r = np.array([0.2, -0.1, 0.15])
    points, _ = cv2.projectPoints(marker_points(0.12), r, t, camera.matrix, camera.distortion)
    pose = estimate_pose(Marker(7, points.reshape(4, 2)), camera, 0.12)
    assert pose is not None
    assert np.allclose(pose.translation, t, atol=1e-5)
    assert np.allclose(pose.rotation, r, atol=1e-4)
    assert estimate_pose(Marker(7, np.zeros((4, 2))), camera, 0.12) is None
    with pytest.raises(ValueError):
        marker_advice(scene("center")[:400], camera)
