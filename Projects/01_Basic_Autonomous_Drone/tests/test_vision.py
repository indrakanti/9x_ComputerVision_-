import pytest

cv2 = pytest.importorskip("cv2")
np = pytest.importorskip("numpy")


def test_scene_and_colors() -> None:
    from dronevision.vision import pixel_bgr, synthetic_scene, to_gray, to_hsv, to_rgb

    image = synthetic_scene()
    assert image.shape == (60, 80, 3)
    assert pixel_bgr(image, 60, 45) == (0, 255, 255)
    assert tuple(to_rgb(image)[45, 60]) == (255, 255, 0)
    assert tuple(to_hsv(image)[45, 60]) == (30, 255, 255)
    assert to_gray(image)[45, 60] == 226


def test_resize_and_validation() -> None:
    from dronevision.vision import pixel_bgr, resize_bgr, synthetic_scene, to_hsv

    image = synthetic_scene()
    bigger = resize_bgr(image, 160, 120)
    assert bigger.shape == (120, 160, 3)
    assert pixel_bgr(bigger, 120, 90) == (0, 255, 255)
    with pytest.raises(ValueError):
        pixel_bgr(image, 80, 0)
    with pytest.raises(ValueError):
        to_hsv(np.empty((0, 0, 3), dtype=np.uint8))
    with pytest.raises(ValueError):
        resize_bgr(image, 0, 10)
