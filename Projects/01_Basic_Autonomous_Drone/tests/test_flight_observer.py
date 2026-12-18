import json
from dataclasses import replace
from hashlib import sha256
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


    def test_review_rejects_delayed_or_unobserved_transitions(self):
        for mode in ("takeoff_delay", "land_delay", "preflight_gap", "active_gap",
                     "active_unknown", "land_without_air", "post_ground_unknown",
                     "nonfinite_timestamp"):
            with self.subTest(mode=mode), TemporaryDirectory() as tmp:
                rows = fixture()
                for row in rows:
                    t = row["at"]
                    if mode == "takeoff_delay" and t > 1.41:
                        row["at"] += 20
                    elif mode == "land_delay" and t > 2.41:
                        row["at"] += 20
                    elif mode == "preflight_gap" and t >= 1.41:
                        row["at"] += 2
                    elif mode == "active_gap" and t >= 2.2:
                        row["at"] += 1
                    elif mode == "active_unknown" and 2.1 <= t <= 2.4:
                        row["packet"] = row["packet"].replace("tof:65", "tof:8")
                    elif mode == "post_ground_unknown" and t >= 4:
                        row["packet"] = row["packet"].replace("tof:8", "tof:65")
                    elif mode == "nonfinite_timestamp" and t == 4.1:
                        row["at"] = float("inf")
                if mode == "land_without_air":
                    rows = [r for r in rows if not 1.41 < r["at"] < 2.41]
                path = Path(tmp)/"trace.jsonl"
                path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
                with self.assertRaises(ValueError):
                    review_trace(path)

    def test_review_rejects_transport_failure_record(self):
        for event in ({"transport_fault": "takeoff", "reason": "rejected"},
                      {"telemetry_rejected": True}):
            with self.subTest(event=event), TemporaryDirectory() as tmp:
                rows = fixture()
                rows.insert(22, {"at": 2.05, **event})
                path = Path(tmp)/"trace.jsonl"
                path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
                with self.assertRaises(ValueError):
                    review_trace(path)

    def test_deadlines_with_continuous_packets(self):
        for delayed in ("takeoff", "land"):
            rows = [{"at": i/10, "packet": packet().decode(), "truth": "GROUND"}
                    for i in range(20)]
            rows.append({"at": 2., "command": "takeoff"})
            if delayed == "takeoff":
                for i in range(21, 71):
                    rows.append({"at": i/10, "packet": packet().decode(), "truth": "UNKNOWN"})
                expected = "Takeoff confirmation deadline"
            else:
                for i in range(21, 30):
                    rows.append({"at": i/10, "packet": packet(True, 1).decode(),
                                 "truth": "AIRBORNE"})
                rows.append({"at": 3., "command": "land"})
                for i in range(31, 81):
                    rows.append({"at": i/10, "packet": packet(True, 1).decode(),
                                 "truth": "AIRBORNE"})
                expected = "Landing confirmation deadline"
            with self.subTest(delayed=delayed), TemporaryDirectory() as tmp:
                path = Path(tmp)/"trace.jsonl"
                path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, expected):
                    review_trace(path)

    def test_ambiguous_truth_cannot_restart_latency_clock(self):
        rows = fixture()[:16]
        for i in range(15, 42):
            valid = i >= 38
            truth = "AIRBORNE" if i == 15 or valid else "UNKNOWN"
            rows.append({"at": i/10, "packet": packet(valid, int(valid)).decode(),
                         "truth": truth})
        rows.append({"at": 4.11, "command": "land"})
        for i in range(42, 60):
            rows.append({"at": i/10, "packet": packet(False, 1).decode(), "truth": "GROUND"})
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"trace.jsonl"
            path.write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "late independent"):
                review_trace(path)

    def test_manifest_acceptance_and_duplicate_video_rejection(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            profile, calibration, manifest = (root/x for x in ("p", "c", "m"))
            profile.write_text("test", encoding="utf-8")
            calibration.write_text("test", encoding="utf-8")
            data = fingerprint(profile, calibration)
            data.update(kind="physical", reviewed_by="TEST ONLY", site="test",
                        aircraft_serial="TEST123", protocol_review="test", trials=[])
            for i in range(20):
                rows = fixture()
                for row in rows:
                    row["at"] += i*10
                content = "\n".join(json.dumps(r) for r in rows).encode()
                path = root/f"test{i}.jsonl"
                path.write_bytes(content)
                data["trials"].append({
                    "trace": path.name, "sha256": sha256(content).hexdigest(),
                    "video_reference": f"synthetic fixture {i}", "safe": True,
                    "intervention": False, "complete": i < 18,
                })
            manifest.write_text(json.dumps(data), encoding="utf-8")
            self.assertEqual(check_release(manifest, profile, calibration), "TEST123")
            data["trials"][17]["complete"] = False
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "90%"):
                check_release(manifest, profile, calibration)
            data["trials"][17]["complete"] = True
            data["trials"][19]["video_reference"] = data["trials"][0]["video_reference"]
            manifest.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Reused"):
                check_release(manifest, profile, calibration)
