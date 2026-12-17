from dataclasses import replace
from unittest import TestCase

from dronevision.mission import Decision
from dronevision.safety import Limits, RC, Request, Supervisor, mission_request
from dronevision.safety_demo import healthy, scenarios


class TestSafety(TestCase):
    def test_fault_trace(self):
        results = dict(scenarios())
        expected = {
            "low_preflight": "WAIT", "takeoff": "TAKEOFF", "await_airborne": "WAIT",
            "airborne": "HOLD", "clamp": "RC", "invalid_rc": "HOLD", "land": "LAND",
            "old_ground": "WAIT", "ground": "WAIT", "no_rearm": "WAIT",
            "link_lost": "OPERATOR_REQUIRED", "link_return": "LAND", "link_wait": "WAIT",
            "frame_hold": "HOLD", "frame_land": "LAND", "battery_land": "LAND",
            "area_lost": "OPERATOR_REQUIRED", "transport_fault": "OPERATOR_REQUIRED",
            "land_timeout": "OPERATOR_REQUIRED", "clock_fault": "OPERATOR_REQUIRED",
        }
        assert {k: v.action for k, v in results.items()} == expected
        assert results["clamp"].rc == RC(-20, 20, 0, 20)
        assert all(d.rc == RC() for d in results.values() if d.action != "RC")
        assert results["old_ground"].state == "LANDING"
        assert results["ground"].state == results["no_rearm"].state == "LANDED"
        assert results["land_timeout"].state == results["transport_fault"].state == "FAULT"


    def test_preflight_requires_explicit_permission_and_freshness(self):
        for changes in ({"operator_ok": False}, {"clearance_ok": False}, {"landing_ok": False},
                        {"telemetry_at": -1}, {"link_at": -1}, {"frame_at": -1},
                        {"abort": True}, {"transport_fault": True}, {"flight": "UNKNOWN"}):
            assert Supervisor().update(
                0, replace(healthy(0, 1, "GROUND"), **changes), Request("TAKEOFF")
            ).reason == "preflight_rejected"


    def test_timeouts_and_recovery(self):
        sup = Supervisor(Limits(transition_timeout=2))
        sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
        assert sup.update(2, healthy(2, 2, "GROUND")).reason == "takeoff_unconfirmed"
        assert sup.update(3, healthy(3, 3, "GROUND")).state == "LANDED"
        sup = Supervisor(Limits(flight_timeout=3))
        sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
        sup.update(1, healthy(1, 2))
        assert sup.update(1.5, healthy(1.5, 2)).action == "HOLD"
        assert sup.update(2, healthy(2, 3), Request("MOVE", RC(forward=5))).action == "RC"
        assert sup.update(3, healthy(3, 4)).reason == "flight_timeout"


    def test_invalid_limits_and_adapter(self):
        with self.assertRaises(ValueError):
            Limits(takeoff_battery=10)
        with self.assertRaises(ValueError):
            RC().bounded(0)
        assert mission_request(Decision("TRACK", 0, "LEFT", "")) == Request("MOVE", RC(-10))
        assert mission_request(Decision("COMPLETE", 1, "HOLD", "")) == Request("LAND")
        assert mission_request(Decision("RECOVER", 0, "HOLD", "")) == Request()
