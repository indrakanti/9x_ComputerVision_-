import unittest

from dronevision.frame_health import FrameGate


class FrameHealthTests(unittest.TestCase):
    def test_reject_and_reset(self):
        g = FrameGate()
        self.assertTrue(g.accept(1, 10., 10.05))
        self.assertFalse(g.accept(1, 10.1, 10.15))
        self.assertFalse(g.accept(2, 10., 10.05))
        self.assertFalse(g.accept(2, 10.1, 10.5))
        self.assertFalse(g.accept(2, 10.2, 10.1))
        self.assertFalse(g.accept(2, float("nan"), 10.2))
        self.assertTrue(g.accept(2, 10.2, 10.25))
        self.assertFalse(g.accept(3, 10.21, 10.22))
        g.reset()
        self.assertTrue(g.accept(0, 1., 1.1))

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            FrameGate(0)
