from dataclasses import replace

from dronevision.leader import Profile
from dronevision.leader_benchmark import evaluate
from dronevision.leader_replay import scene, trace
from dronevision.leader_vision import observe


def test_color_and_marker():
    for mode in (0, 1):
        p = replace(Profile(), target_kind=mode)
        left = observe(scene(p, "left"), p, 1, 0)
        right = observe(scene(p, "right"), p, 2, .1)
        assert left.target and left.x < -.3
        assert right.target and right.x > .3
        assert not observe(scene(p, "lost"), p, 3, .2).target
        assert observe(scene(p, "finish"), p, 4, .3).finish


def test_image_replays():
    for mode in (0, 1):
        p = replace(Profile(), target_kind=mode)
        rows = trace(p, ("left", "right", "left", "right"))
        assert rows[-1][1] == "LANDED", rows
        assert rows[-2][4] == "FINISH_REQUESTED", rows
        assert any(r[-1].startswith("rc 0 0 0 -") for r in rows)
        assert any(r[-1].startswith("rc 0 0 0 ") and int(r[-1].split()[-1]) > 0 for r in rows)
        rows = trace(p, fault=True)
        assert rows[-2][4] == "ABORTED", rows


def test_seeded_benchmark():
    assert evaluate(Profile())["passed"] == 20
