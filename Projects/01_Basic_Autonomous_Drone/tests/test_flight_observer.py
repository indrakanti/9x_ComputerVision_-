import json
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from dronevision.flight_observer import FlightObserver, parse_state
from dronevision.qualification import check_release, fingerprint, review_trace


def packet(air=False, motor=0, battery=80):
    h = 65 if air else 0
    tof = 65 if air else 8
    return f"bat:{battery};h:{h};tof:{tof};vgx:0;vgy:0;vgz:0;time:{motor};".encode()


def fixture():
    rows = []
    for i in range(15):
        rows.append({"at": i/10, "packet": packet().decode(), "truth": "GROUND"})
    rows.append({"at": 1.41, "command": "takeoff"})
    for i in range(15, 25):
        rows.append({"at": i/10, "packet": packet(True, 1).decode(), "truth": "AIRBORNE"})
    rows.append({"at": 2.41, "command": "land"})
    for i in range(25, 42):
        rows.append({"at": i/10, "packet": packet(False, 1).decode(), "truth": "GROUND"})
    return rows


class TestObserver(TestCase):
    def test_strict_parse(self):
        self.assertEqual(parse_state(packet(), 0).battery, 80)
        for raw in (b"bat:80;", packet()+b"bat:80;", packet().replace(b"tof:8", b"tof:999")):
            with self.assertRaises(ValueError):
                parse_state(raw, 0)

    def test_observer_does_not_accept_cached_evidence(self):
        o = FlightObserver()
        for i in range(15):
            s = parse_state(packet(), i/10)
            d = o.update(i/10, s)
        self.assertEqual(d.flight, "GROUND")
        o.command("takeoff", 1.41)
        self.assertEqual(o.update(1.5, s).flight, "UNKNOWN")
        s = parse_state(packet(True, 1), 1.6)
        for i in range(8):
            self.assertEqual(o.update(1.6+i*.02, s).flight, "UNKNOWN")
        for i in range(17, 22):
            s = parse_state(packet(True, 1), i/10)
            d = o.update(i/10, s)
        self.assertEqual(d.flight, "AIRBORNE")
        self.assertEqual(o.update(2.6, s).flight, "UNKNOWN")

    def test_height_alone_cannot_confirm(self):
        o = FlightObserver()
        for i in range(15):
            o.update(i/10, parse_state(packet(), i/10))
        o.command("takeoff", 1.41)
        for i in range(15, 25):
            s = replace(parse_state(packet(True, 1), i/10), tof=8)
            self.assertEqual(o.update(i/10, s).flight, "UNKNOWN")

    def test_evidence_review_rejects_false_positives(self):
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"trace.jsonl"
            rows = fixture()
            path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            self.assertLessEqual(review_trace(path), 2)
            rows[20]["truth"] = "GROUND"
            path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            with self.assertRaises(ValueError):
                review_trace(path)

    def test_manifest_fails_closed(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile, calibration, manifest = (root/x for x in ("p", "c", "m"))
            profile.write_text("test", encoding="utf-8")
            calibration.write_text("test", encoding="utf-8")
            data = fingerprint(profile, calibration)
            data.update(kind="synthetic", reviewed_by="test", site="test",
                        aircraft_serial="TEST123", protocol_review="test", trials=[])
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                check_release(manifest, profile, calibration)
            data["kind"] = "physical"
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(ValueError):
                check_release(manifest, profile, calibration)
