import unittest

from dronevision.follow import Advice, Follower, Observation, bin_for, normalized_error
from dronevision.follow_demo import replay, simulate


class FollowTests(unittest.TestCase):
    def test_bins(self):
        self.assertEqual([bin_for(x, 9) for x in range(9)],
                         ["LEFT"] * 3 + ["CENTER"] * 3 + ["RIGHT"] * 3)
        self.assertEqual(bin_for(0, 1), "CENTER")
        self.assertEqual(normalized_error(4, 9), 0)
        self.assertEqual(bin_for(2.5, 9), "CENTER")
        self.assertEqual(bin_for(5.5, 9), "RIGHT")

    def test_confirmation_and_loss(self):
        f = Follower()
        right = Observation(80, 100, 5)
        self.assertEqual(f.update(right), Advice())
        self.assertEqual(f.update(right), Advice("RIGHT", 15))
        self.assertEqual(f.update(None), Advice())
        self.assertEqual(f.update(right), Advice())
        self.assertEqual(f.update(right), Advice("RIGHT", 15))
        self.assertEqual(f.update(Observation(10, 100, 5)), Advice())
        self.assertEqual(f.update(Observation(10, 100, 5)), Advice("LEFT", -15))
        self.assertEqual(f.update(Observation(50, 100, 30)), Advice("STOP"))

    def test_invalid_observations(self):
        f = Follower(confirmations=1)
        for obs in (Observation(10, 100, 5, True), Observation(-1, 100, 5),
                    Observation(float("nan"), 100, 5), Observation(1, 0, 5),
                    Observation(1, 100, float("inf")), Observation(1, 100, 0),
                    Observation(1, 100, 101)):
            self.assertEqual(f.update(obs), Advice())
        with self.assertRaises(ValueError):
            Follower(stop_percent=0)
        with self.assertRaises(ValueError):
            Follower(confirmations=0)

    def test_replay_and_simulation(self):
        self.assertEqual(replay(), [
            "HOLD", "RIGHT", "HOLD", "HOLD", "RIGHT", "HOLD", "FORWARD", "HOLD", "STOP"
        ])
        for x, direction in [(85, "RIGHT"), (15, "LEFT")]:
            trace = simulate(x)
            self.assertIn(direction, trace)
            self.assertIn("FORWARD", trace)
            self.assertEqual(trace[-1], "STOP")
