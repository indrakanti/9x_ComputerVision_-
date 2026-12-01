import pytest

from dronevision.basics import target_percentage


@pytest.mark.parametrize(("target", "total", "expected"), [(0, 10, 0), (3, 10, 30), (10, 10, 100)])
def test_coverage(target: int, total: int, expected: float) -> None:
    assert target_percentage(target, total) == expected


@pytest.mark.parametrize(("target", "total"), [(-1, 10), (11, 10), (0, 0)])
def test_invalid(target: int, total: int) -> None:
    with pytest.raises(ValueError):
        target_percentage(target, total)
