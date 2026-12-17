from unittest import TestCase

from dronevision.capstone import command_for
from dronevision.hands_off import HandsOffSession, Permit
from dronevision.leader import LeaderController, LeaderSample, Profile


def packet(air=False, motor=0, battery=80):
    h = 65 if air else 0
    tof = 65 if air else 8
    return f"bat:{battery};h:{h};tof:{tof};vgx:0;vgy:0;vgz:0;time:{motor};".encode()


class ScriptEngine:
    def __init__(self):
        self.c = LeaderController(Profile())

    def step(self, now, s, start, image):
        sample = LeaderSample(s.frame_sequence, s.frame_at, 0, 0, .02,
                              image == "target", image == "finish")
        d = self.c.tick(now, s, sample, start)
        return (d.safety.state, d.safety.action, d.safety.reason, d.mission.state,
                str(d.mission.waypoint), command_for(d.safety))


def run_trace(engine, stop=False):
    session = HandsOffSession(engine, Permit(True, True, True))
    rows = []
    for i in range(65):
        t = i/10
        air = 16 <= i < 29
        motor = int(i >= 16)
        image = "finish" if 25 <= i <= 28 else "target"
        result = session.tick(t, t, packet(air, motor), i, t, image,
                              start=i in (15, 23), stop=stop and i == 25)
        rows.append(result)
        if result[-1] in ("takeoff", "land"):
            session.sent(result[-1], t+.001)
        if result[0] in ("LANDED", "FAULT"):
            break
    return rows


class TestHandsOff(TestCase):
    def test_no_interaction_after_start(self):
        rows = run_trace(ScriptEngine())
        self.assertEqual(rows[-1][0], "LANDED")
        self.assertEqual(sum(r[-1] == "takeoff" for r in rows), 1)
        self.assertEqual(sum(r[-1] == "land" for r in rows), 1)
        self.assertTrue(any(r[-1].startswith("rc 0 9") for r in rows))

    def test_emergency_stop(self):
        rows = run_trace(ScriptEngine(), stop=True)
        self.assertEqual(rows[25][-1], "land")
        self.assertEqual(rows[-1][0], "LANDED")
        self.assertFalse(any(r[-1].startswith("rc") for r in rows[26:]))

    def test_preflight_no_evidence_no_launch(self):
        c = HandsOffSession(ScriptEngine(), Permit(True, True, True))
        r = c.tick(0, 0, packet(), 0, 0, "target", start=True)
        self.assertEqual(r[-1], "")
        for i in range(1, 20):
            t = i/10
            r = c.tick(t, t, packet(), i, t, "target", start=True)
            self.assertEqual(r[-1], "")
