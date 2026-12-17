import unittest

from dronevision.follow import Advice, Observation
from dronevision.pid import PID, Gains, SmoothFollower
from dronevision.pid_demo import replay, simulate


class PIDTests(unittest.TestCase):
    def test_terms(self):
        p = PID(Gains(10, 2, 1, 100))
        self.assertAlmostEqual(p.step(0.5, 0.1), 5.1)
        self.assertAlmostEqual(p.step(0.4, 0.1), 3.18)
        p.reset()
        self.assertAlmostEqual(p.step(0.4, 0.1), 4.08)

    def test_saturation_and_invalid(self):
        p = PID(Gains(100, 10, 0))
        for _ in range(50):
            self.assertEqual(p.step(1, 0.1), 20)
        self.assertEqual(p.integral, 0)
        for dt in (0, -1, float("nan"), 0.3):
            with self.assertRaises(ValueError):
                p.step(1, dt)
        with self.assertRaises(ValueError):
            Gains(kp=-1)

    def test_follower(self):
        f = SmoothFollower()
        o = Observation(80, 100, 5)
        self.assertEqual(f.update(o, 0.1), Advice())
        self.assertEqual(f.update(o, 0.1), Advice("RIGHT", 8))
        self.assertEqual(f.update(None, 0.1), Advice())
        self.assertEqual(f.update(o, 0.1), Advice())
        self.assertEqual(f.update(o, 0.3), Advice())
        self.assertEqual(f.update(Observation(49.5, 100, 30), 0.1), Advice("STOP"))
        self.assertEqual(f.update(Observation(10, 100, 5, True), 0.1), Advice())
        trace = replay()
        self.assertEqual(trace[5], Advice())
        self.assertEqual(trace[-1], Advice("STOP"))
        self.assertIn(Advice("FORWARD", forward=10), trace)
        self.assertTrue(all(abs(a.lateral) <= 20 for a in trace))

    def test_simulation(self):
        p = simulate(Gains(30, 0, 0))
        pid = simulate(Gains())
        self.assertEqual(len(pid), 160)
        self.assertTrue(all(abs(u) <= 20 for _, u in pid))
        self.assertLess(abs(pid[-1][0]), abs(p[-1][0]))
        self.assertLess(abs(pid[-1][0]), 0.03)
