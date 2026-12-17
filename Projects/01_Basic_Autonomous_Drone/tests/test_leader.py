from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from dronevision.capstone import command_for
from dronevision.competition_score import Round, two_rounds
from dronevision.leader import LeaderController, LeaderSample, Profile, load_profile
from dronevision.safety import Status


class TestLeader(TestCase):
    def test_follow_end_and_reacquire(self):
        c = LeaderController(Profile())
        commands = []
        for i, (x, target, finish) in enumerate([
            (0, True, False), (0, True, False), (0, True, False), (0, True, False),
            (.5, True, False), (0, False, False), (0, True, False), (0, True, False),
            (0, False, True), (0, False, True), (0, False, True),
        ]):
            t = i/10
            s = Status(80, t, t, "GROUND" if i == 0 else "AIRBORNE",
                       i, t, True, True, True, flight_observed_at=t)
            d = c.tick(t, s, LeaderSample(i, t, x, 0, .02, target, finish), i == 0)
            commands.append(command_for(d.safety))
        self.assertEqual(commands[0], "takeoff")
        self.assertEqual(commands[3], "rc 0 9 0 0")
        self.assertGreater(int(commands[4].split()[-1]), 0)
        self.assertEqual(commands[5:7], ["rc 0 0 0 0"]*2)
        self.assertEqual(commands[-1], "land")
        old = replace(s, flight="GROUND", telemetry_at=1.1, link_at=1.1)
        self.assertEqual(c.tick(1.1, old).safety.state, "LANDING")
        self.assertEqual(c.tick(1.2, replace(old, flight_observed_at=1.2,
                                            telemetry_at=1.2, link_at=1.2)).safety.state, "LANDED")

    def test_profile(self):
        p = load_profile("configs/leader_practice.txt")
        self.assertEqual(p, Profile())
        with self.assertRaises(ValueError):
            replace(p, forward=21)
        with TemporaryDirectory() as directory:
            f = Path(directory)/"bad.txt"
            f.write_text("h_min 22\nh_min 30\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_profile(f)

    def test_score(self):
        perfect = Round(True, ("correct",)*3, True, time_left=15)
        partial = Round(True, ("correct", "wrong", "missed"), False, reset=True)
        self.assertEqual((perfect.score, partial.score), (80, 35))
        self.assertEqual(two_rounds(perfect, partial), (68.75, 80, 15))
        with self.assertRaises(ValueError):
            Round(False, ("correct",)*3, True, time_left=1)
