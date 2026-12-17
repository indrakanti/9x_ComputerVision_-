import pytest

pytest.importorskip("cv2")
np = pytest.importorskip("numpy")


@pytest.mark.parametrize(("name", "action"), [
    ("static", "OBSERVE"), ("translate", "OBSERVE"), ("expand", "STOP_EXPANSION"),
    ("blank", "HOLD"), ("red", "STOP_RED"), ("side_red", "OBSERVE"),
    ("stale", "HOLD"), ("local", "HOLD"),
])
def test_scenes(name, action):
    from dronevision.motion import barrier_fraction, estimate_motion, perception_advice
    from dronevision.motion_demo import scene

    a, b, fresh = scene(name)
    m = estimate_motion(a, b)
    red = barrier_fraction(b)
    assert perception_advice(fresh, m, red) == action
    if name == "translate":
        assert m.confident and m.dx == pytest.approx(5, abs=0.3)
        assert m.dy == pytest.approx(-3, abs=0.3)
        assert m.scale == pytest.approx(1, abs=0.02)
    if name == "expand":
        assert m.confident and m.scale == pytest.approx(1.1, abs=0.02)
    if name in ("blank", "local"):
        assert not m.confident
    if name == "red":
        assert red == pytest.approx(8000/19200)


def test_fail_closed():
    from dronevision.motion import Motion, estimate_motion, perception_advice

    assert perception_advice(False, Motion(confident=True), 1) == "HOLD"
    assert perception_advice(True, Motion(), 0.5) == "STOP_RED"
    assert perception_advice(True, Motion(confident=True, scale=float("nan")), 0) == "HOLD"
    with pytest.raises(ValueError):
        estimate_motion(np.zeros((80, 80), dtype=np.uint8),
                        np.zeros((40, 40), dtype=np.uint8))
