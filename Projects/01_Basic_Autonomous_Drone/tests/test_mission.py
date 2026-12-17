import tempfile
import unittest
from pathlib import Path

from dronevision.mission import Evidence, Mission, Sample, Waypoint, load_route
from dronevision.mission_demo import ROUTE, run


class MissionTests(unittest.TestCase):
    def test_route(self):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "route.txt"
            path.write_text("marker 7 # gate\nyellow\nmarker 8\n", encoding="utf-8")
            self.assertEqual(load_route(path), ROUTE)
            for invalid in ("", "marker 50", "marker -1", "marker 7\nmarker 7",
                            "yellow extra", "marker 1x", "marker 007"):
                path.write_text(invalid, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_route(path)

    def test_nominal_and_fault_replays(self):
        rows = run()
        nominal = [r for r in rows if r[0] == "nominal"]
        self.assertEqual(nominal[-1][1:], ("COMPLETE", 3, "LAND_REQUEST", "route_complete"))
        self.assertEqual([r[2] for r in nominal if r[4] == "waypoint_complete"], [1, 2])
        self.assertIn(("recovery", "RECOVER", 0, "HOLD", "target_invalid"), rows)
        self.assertIn(("recovery", "ACQUIRE", 1, "HOLD", "waypoint_complete"), rows)
        self.assertIn(("hazard", "ABORTED", 0, "HOLD", "hazard"), rows)
        self.assertIn(("timeout", "ABORTED", 0, "HOLD", "recovery_timeout"), rows)
        self.assertIn(("duplicate", "ACQUIRE", 0, "HOLD", "frame_invalid"), rows)
        self.assertIn(("clock", "ABORTED", 0, "HOLD", "clock_invalid"), rows)

    def test_deadlines_and_latches(self):
        m = Mission(ROUTE, mission_timeout=1)
        m.start(0)
        self.assertEqual(m.update(1).reason, "mission_timeout")
        self.assertEqual(m.update(2).state, "ABORTED")
        with self.assertRaises(ValueError):
            m.start(3)
        m = Mission(ROUTE, waypoint_timeout=1)
        m.start(0)
        self.assertEqual(m.update(1).reason, "waypoint_timeout")

    def test_no_false_arrival(self):
        m = Mission((Waypoint("marker", 7),))
        m.start(0)
        e = Evidence(Waypoint("marker", 7), "ARRIVED")
        for i in (1, 2, 3):
            d = m.update(i/10+0.01, Sample(i, i/10, "OBSERVE", e))
            self.assertEqual(d.waypoint, 0)
        # Duplicate frame cancels the arrival confirmation.
        d = m.update(0.32, Sample(3, 0.3, "OBSERVE", e))
        self.assertEqual(d.state, "RECOVER")
        for i in (4, 5, 6):
            d = m.update(i/10+0.01, Sample(i, i/10, "OBSERVE", e))
            self.assertEqual(d.waypoint, 0)
        d = m.update(0.71, Sample(7, 0.7, "OBSERVE", e))
        self.assertEqual(d.state, "COMPLETE")
