from dataclasses import replace
from unittest import TestCase

from dronevision.capstone import Controller, command_for
from dronevision.mission import Evidence, Sample, Waypoint
from dronevision.safety import Status


def status(t, seq, flight="AIRBORNE"):
    return Status(80, t, t, flight, seq, t, True, True, True, flight_observed_at=t)


class TestCapstone(TestCase):
    def test_integrated_trace(self):
        yellow = Waypoint("yellow")
        c = Controller((yellow,))
        self.assertEqual(command_for(c.tick(0, status(0, 0, "GROUND"), start=True).safety),
                         "takeoff")
        self.assertEqual(c.tick(.1, replace(status(.1, 1), flight_observed_at=0))
                         .safety.state, "TAKING_OFF")
        self.assertEqual(command_for(c.tick(.2, status(.2, 2)).safety), "rc 0 0 0 0")
        for n in (3, 4, 5):
            t = n/10
            d = c.tick(t, status(t, n), Sample(n, t, "OBSERVE", Evidence(yellow, "APPROACH")))
        self.assertEqual(command_for(d.safety), "rc 0 10 0 0")
        d = c.tick(.6, status(.6, 6), Sample(10, .6, "OBSERVE", Evidence(yellow, "APPROACH")))
        self.assertEqual(command_for(d.safety), "rc 0 0 0 0")
        d = c.tick(.7, status(.7, 7), Sample(7, .7, "STOP_RED"))
        self.assertEqual(d.mission.state, "ABORTED")
        self.assertEqual(command_for(d.safety), "land")
        self.assertEqual(c.tick(.8, replace(status(.8, 8, "GROUND"), flight_observed_at=.6))
                         .safety.state, "LANDING")
        self.assertEqual(c.tick(.9, status(.9, 9, "GROUND")).safety.state, "LANDED")

    def test_never_arm_implicitly(self):
        c = Controller((Waypoint("yellow"),))
        self.assertEqual(command_for(c.tick(0, status(0, 0, "GROUND")).safety), "")
        self.assertEqual(command_for(c.tick(1, replace(status(1, 1, "GROUND"), battery=20),
                                            start=True).safety), "")
