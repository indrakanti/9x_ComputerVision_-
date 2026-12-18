from dataclasses import replace
from unittest import TestCase

from dronevision.mission import Decision
from dronevision.safety import (
    RC,
    Limits,
    Request,
    Supervisor,
    dispatch_inputs_fresh,
    mission_request,
)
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
            "transport_ground": "WAIT",
            "land_timeout": "OPERATOR_REQUIRED", "clock_fault": "OPERATOR_REQUIRED",
            "stale_takeoff": "WAIT", "fresh_takeoff": "HOLD", "air_age_boundary": "RC",
            "stale_active": "LAND", "stale_ground": "WAIT", "ground_age_boundary": "WAIT",
            "late_ground": "OPERATOR_REQUIRED", "late_ground_latched": "OPERATOR_REQUIRED",
        }
        assert {k: v.action for k, v in results.items()} == expected
        assert results["clamp"].rc == RC(-20, 20, 0, 20)
        assert all(d.rc == RC() for d in results.values() if d.action != "RC")
        assert results["old_ground"].state == "LANDING"
        assert results["ground"].state == results["no_rearm"].state == "LANDED"
        assert results["land_timeout"].state == "FAULT"
        assert results["transport_fault"].state == "LANDING"
        assert results["transport_ground"].state == "LANDED"
        assert results["stale_ground"].state == "LANDING"
        assert results["ground_age_boundary"].state == "LANDED"
        assert results["late_ground"].state == results["late_ground_latched"].state == "FAULT"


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


    def test_invalid_airborne_evidence_cannot_confirm_takeoff(self):
        for observed in (-1, 0, 0.5, 2.001, float("nan"), float("inf")):
            with self.subTest(observed=observed):
                sup = Supervisor()
                sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
                d = sup.update(2, replace(healthy(2, 2), flight_observed_at=observed))
                self.assertEqual((d.state, d.action, d.rc), ("TAKING_OFF", "WAIT", RC()))
                # A subsequently fresh observation may confirm an in-time takeoff.
                d = sup.update(2.25, replace(healthy(2.25, 3), flight_observed_at=2.25))
                self.assertEqual((d.state, d.action), ("ACTIVE", "HOLD"))

    def test_active_motion_requires_fresh_post_takeoff_observation(self):
        for observed in (-1, 1, 1.5, 2.999, 4.001, float("nan"), float("inf")):
            with self.subTest(observed=observed):
                sup = Supervisor()
                sup.update(1, healthy(1, 1, "GROUND"), Request("TAKEOFF"))
                sup.update(2, replace(healthy(2, 2), flight_observed_at=2))
                d = sup.update(4, replace(healthy(4, 3), flight_observed_at=observed),
                               Request("MOVE", RC(forward=10)))
                self.assertEqual((d.state, d.action, d.rc), ("LANDING", "LAND", RC()))
                self.assertEqual(d.reason, "flight_state_uncertain")
                self.assertEqual(sup.update(4.25, healthy(4.25, 4),
                                            Request("MOVE", RC(forward=10))).action, "WAIT")

        # Exactly the configured freshness limit is valid; one millisecond later is not.
        sup = Supervisor()
        sup.update(1, healthy(1, 1, "GROUND"), Request("TAKEOFF"))
        sup.update(2, healthy(2, 2))
        d = sup.update(3, replace(healthy(3, 3), flight_observed_at=2),
                       Request("MOVE", RC(forward=10)))
        self.assertEqual((d.state, d.action, d.rc), ("ACTIVE", "RC", RC(forward=10)))
        d = sup.update(3.001, replace(healthy(3.001, 4), flight_observed_at=2),
                       Request("MOVE", RC(forward=10)))
        self.assertEqual((d.state, d.action), ("LANDING", "LAND"))

    def test_ground_confirmation_requires_fresh_post_land_observation(self):
        for observed in (-1, 1.9, 2, 2.1, 3.999, 5.001, float("nan"), float("inf")):
            with self.subTest(observed=observed):
                sup = Supervisor()
                sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
                sup.update(1, healthy(1, 2))
                sup.update(2, healthy(2, 3), Request("LAND"))
                d = sup.update(5, replace(healthy(5, 4, "GROUND"), flight_observed_at=observed))
                self.assertEqual((d.state, d.action, d.rc), ("LANDING", "WAIT", RC()))
                d = sup.update(5.5, replace(healthy(5.5, 5, "GROUND"), flight_observed_at=4.5))
                self.assertEqual((d.state, d.action), ("LANDED", "WAIT"))

    def test_landing_deadline_precedes_ground_confirmation(self):
        for now, expected in ((6.999, "LANDED"), (7, "FAULT"), (7.001, "FAULT"), (20, "FAULT")):
            with self.subTest(now=now):
                sup = Supervisor()
                sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
                sup.update(1, healthy(1, 2))
                sup.update(2, healthy(2, 3), Request("LAND"))
                d = sup.update(now, healthy(now, 4, "GROUND"))
                self.assertEqual(d.state, expected)
                self.assertEqual(d.rc, RC())
                if expected == "FAULT":
                    self.assertEqual((d.action, d.reason),
                                     ("OPERATOR_REQUIRED", "landing_unconfirmed"))
                    d = sup.update(now+1, healthy(now+1, 5, "GROUND"), Request("TAKEOFF"))
                    self.assertEqual((d.state, d.action), ("FAULT", "OPERATOR_REQUIRED"))

    def test_dispatch_rechecks_expiry_and_requires_explicit_observation(self):
        limits = Limits()
        status = replace(healthy(2, 1), flight_observed_at=1.25)
        self.assertTrue(dispatch_inputs_fresh(2.25, status, limits))
        self.assertFalse(dispatch_inputs_fresh(2.251, replace(status, frame_at=2.251), limits))
        for field in ("telemetry_at", "link_at", "frame_at", "flight_observed_at"):
            for timestamp in (-1, 3, float("nan"), float("inf")):
                with self.subTest(field=field, timestamp=timestamp):
                    self.assertFalse(dispatch_inputs_fresh(
                        2, replace(status, **{field: timestamp}), limits))
        self.assertFalse(dispatch_inputs_fresh(2, healthy(2, 1), limits))
        self.assertFalse(dispatch_inputs_fresh(2.251, status, limits))

    def test_fresh_but_precommand_evidence_is_invalid_in_active(self):
        sup = Supervisor()
        sup.update(1, healthy(1, 1, "GROUND"), Request("TAKEOFF"))
        sup.update(1.25, healthy(1.25, 2))
        d = sup.update(1.5, replace(healthy(1.5, 3), flight_observed_at=1),
                       Request("MOVE", RC(forward=10)))
        self.assertEqual((d.state, d.action, d.rc), ("LANDING", "LAND", RC()))

    def test_takeoff_exclusive_deadline(self):
        for now, expected in ((4.999, "ACTIVE"), (5, "LANDING"), (5.001, "LANDING")):
            with self.subTest(now=now):
                sup = Supervisor()
                sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
                d = sup.update(now, replace(healthy(now, 2), flight_observed_at=4.75))
                self.assertEqual(d.state, expected)
                self.assertEqual(d.rc, RC())

    def test_persistent_transport_fault_does_not_abandon_landing_monitor(self):
        sup = Supervisor()
        sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
        failed = replace(healthy(1, 2, "UNKNOWN"), transport_fault=True)
        d = sup.update(1, failed)
        self.assertEqual((d.state, d.action), ("LANDING", "LAND"))
        d = sup.update(2, replace(healthy(2, 3), transport_fault=True))
        self.assertEqual((d.state, d.action, d.rc), ("LANDING", "OPERATOR_REQUIRED", RC()))
        # An error ACK is neither proof of failure to land nor proof of touchdown.
        d = sup.update(3, replace(healthy(3, 4, "GROUND"), transport_fault=True))
        self.assertEqual((d.state, d.action), ("LANDED", "WAIT"))

    def test_landing_fault_remains_bounded(self):
        sup = Supervisor()
        sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
        sup.update(1, healthy(1, 2))
        sup.update(2, healthy(2, 3), Request("LAND"))
        for t in (3, 6.999):
            d = sup.update(t, replace(healthy(t, int(t*10)), transport_fault=True))
            self.assertEqual((d.state, d.action), ("LANDING", "OPERATOR_REQUIRED"))
        d = sup.update(7, replace(healthy(7, 70, "GROUND"), transport_fault=True))
        self.assertEqual((d.state, d.reason), ("FAULT", "landing_unconfirmed"))
