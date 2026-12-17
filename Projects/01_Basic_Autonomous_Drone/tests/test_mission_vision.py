import pytest

pytest.importorskip("cv2")


def test_mission_images():
    from dronevision.mission_vision_demo import replay

    trace = replay()
    assert len(trace) == 15
    assert trace[-1].state == "COMPLETE"
    assert trace[-1].action == "LAND_REQUEST"
    assert [d.waypoint for d in trace if d.reason == "waypoint_complete"] == [1, 2]
    fault = replay(True)
    assert fault[-1].state == "ABORTED" and fault[-1].reason == "hazard"


def test_wrong_and_near():
    from dronevision.markers import synthetic_camera
    from dronevision.mission import Waypoint
    from dronevision.mission_vision import observe
    from dronevision.mission_vision_demo import frame

    marker = Waypoint("marker", 7)
    camera = synthetic_camera()
    assert observe(frame(Waypoint("marker", 8), False), marker, camera) is None
    assert observe(frame(marker, True), marker, camera).action == "ARRIVED"
    yellow = Waypoint("yellow")
    assert observe(frame(yellow, True), yellow, camera).action == "ARRIVED"
