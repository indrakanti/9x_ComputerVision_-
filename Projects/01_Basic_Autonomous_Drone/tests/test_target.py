import pytest

pytest.importorskip("cv2")
np = pytest.importorskip("numpy")


@pytest.mark.parametrize(
    ("name", "pixels", "decision"),
    [("far", 400, "APPROACH"), ("near", 3600, "STOP"),
     ("clipped", 2400, "HOLD"), ("lost", 0, "HOLD")],
)
def test_scenes(name, pixels, decision):
    from dronevision.target import approach_decision, detect
    from dronevision.target_demo import scene

    target = detect(scene(name))
    assert (target.pixels if target else 0) == pixels
    assert approach_decision(target) == decision


def test_mask_and_validation():
    from dronevision.target import clean_mask, locate, yellow_mask
    from dronevision.target_demo import scene

    mask = yellow_mask(scene("far"))
    assert mask.shape == (100, 100)
    assert np.count_nonzero(mask) == 401
    clean = clean_mask(mask)
    assert np.count_nonzero(clean) == 400
    target = locate(clean)
    assert target is not None
    assert target.bbox == (40, 40, 20, 20)
    assert target.centroid == (49.5, 49.5)
    with pytest.raises(ValueError):
        clean_mask(mask, 2)
    with pytest.raises(ValueError):
        locate(np.ones((2, 2), dtype=np.uint8))


def test_tie_and_hole():
    from dronevision.target import locate

    mask = np.zeros((50, 50), dtype=np.uint8)
    mask[5:15, 5:15] = 255
    mask[5:15, 25:35] = 255
    target = locate(mask)
    assert target is not None and target.bbox == (5, 5, 10, 10)
    mask[7:9, 7:9] = 0
    target = locate(mask)
    assert target is not None and target.bbox == (25, 5, 10, 10)


def test_vision_follow_trace():
    from dronevision.follow_demo import replay
    from dronevision.follow_vision_demo import vision_trace

    assert vision_trace() == replay()
