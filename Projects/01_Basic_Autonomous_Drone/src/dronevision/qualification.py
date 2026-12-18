"""Review physical evidence before permitting the experimental hands-off host."""
import argparse
import hashlib
import json
from math import isfinite
from pathlib import Path

from dronevision.flight_observer import MAX_PACKET_GAP, FlightObserver, parse_state
from dronevision.safety import Limits


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def fingerprint(profile, calibration, worker=None):
    digest = hashlib.sha256()
    for path in sorted(Path(__file__).parent.glob("*.py")):
        digest.update(path.name.encode())
        digest.update(path.read_bytes())
    if worker:
        digest.update(Path(worker).read_bytes())
    return {"profile_sha256": sha(profile), "calibration_sha256": sha(calibration),
            "software_sha256": digest.hexdigest(), "engine": "native" if worker else "python"}


def review_trace(path):
    """Replay independently annotated packet truth (not command ACK or SDK inference)."""
    return _review_trace(Path(path).read_text(encoding="utf-8"))


def _review_trace(content):
    observer = FlightObserver()
    deadline = Limits().transition_timeout
    last = -1.0
    last_packet = -1.0
    previous_truth = None
    launch_at = land_at = None
    air_truth_at = ground_truth_at = None
    air_confirmed = ground_confirmed = False
    worst_latency = 0.0
    for line in content.splitlines():
        row = json.loads(line)
        if (not isinstance(row, dict) or "transport_fault" in row
                or "telemetry_rejected" in row):
            raise ValueError("Invalid trace record or recorded transport/telemetry failure")
        at = row.get("at")
        if type(at) not in (int, float) or not isfinite(at) or at < 0 or at <= last:
            raise ValueError("Trace times must be finite, nonnegative and strictly increasing")
        last = at
        # Evaluate the same exclusive command-to-confirmation deadline as the live supervisor.
        if launch_at is not None and not air_confirmed and at-launch_at >= deadline:
            raise ValueError("Takeoff confirmation deadline expired")
        if land_at is not None and not ground_confirmed and at-land_at >= deadline:
            raise ValueError("Landing confirmation deadline expired")
        if launch_at is not None and at-last_packet > MAX_PACKET_GAP:
            raise ValueError("Unobserved post-launch interval")
        if "command" in row:
            name = row["command"]
            if set(row) != {"at", "command"}:
                raise ValueError("Ambiguous command record")
            if at-last_packet > MAX_PACKET_GAP:
                raise ValueError("Stale evidence before flight command")
            if (name == "takeoff" and launch_at is None and previous_truth == "GROUND"
                    and observer.result.flight == "GROUND"):
                launch_at = at
            elif (name == "land" and launch_at is not None and land_at is None
                    and air_confirmed and previous_truth == "AIRBORNE"
                    and observer.result.flight == "AIRBORNE"):
                land_at = at
            else:
                raise ValueError("Unexpected/repeated transition or absent independent evidence")
            observer.command(name, at)
            continue
        truth = row.get("truth")
        if truth not in ("GROUND", "AIRBORNE", "UNKNOWN") or not isinstance(row.get("packet"), str):
            raise ValueError("Independent annotation and packet required")
        last_packet = at
        previous_truth = truth
        sample = parse_state(row["packet"].encode("ascii"), at)
        result = observer.update(at, sample)
        if result.flight != "UNKNOWN" and result.flight != truth:
            raise ValueError("False positive flight-state evidence")
        if launch_at is not None and land_at is None:
            # Keep the first truth timestamp: ambiguous annotations cannot restart latency.
            if truth == "AIRBORNE" and air_truth_at is None:
                air_truth_at = at
            if air_truth_at is not None and truth == "GROUND":
                raise ValueError("Unexpected ground truth before landing request")
            if air_confirmed and (truth != "AIRBORNE" or result.flight != "AIRBORNE"):
                raise ValueError("Lost independent airborne evidence during active flight")
            if result.flight == "AIRBORNE" and not air_confirmed:
                air_confirmed = True
                worst_latency = max(worst_latency, at-air_truth_at)
        if land_at is not None:
            if truth == "GROUND" and ground_truth_at is None:
                ground_truth_at = at
            if ground_truth_at is not None and truth == "AIRBORNE":
                raise ValueError("Airborne again after observed touchdown")
            if ground_confirmed and (truth != "GROUND" or result.flight != "GROUND"):
                raise ValueError("Lost independent ground evidence after landing")
            if result.flight == "GROUND" and not ground_confirmed:
                ground_confirmed = True
                worst_latency = max(worst_latency, at-ground_truth_at)
    if not (launch_at is not None and land_at is not None and air_confirmed and ground_confirmed
            and worst_latency <= 2):
        raise ValueError("Incomplete or late independent transition evidence")
    return worst_latency


def check_release(path, profile, calibration, worker=None, serial=None):
    root = Path(path).resolve()
    manifest = json.loads(root.read_text(encoding="utf-8"))
    if manifest.get("kind") != "physical" or not all(
        isinstance(manifest.get(k), str) and manifest[k].strip()
        for k in ("reviewed_by", "site", "aircraft_serial", "protocol_review")
    ):
        raise ValueError("Physical evidence and named human review required")
    if serial is not None and manifest["aircraft_serial"] != serial:
        raise ValueError("Aircraft identity differs from qualified aircraft")
    expected = fingerprint(profile, calibration, worker)
    if any(manifest.get(k) != v for k, v in expected.items()):
        raise ValueError("Profile, calibration, engine or code differs from reviewed build")
    trials = manifest.get("trials")
    if not isinstance(trials, list) or len(trials) < 20:
        raise ValueError("At least 20 independently reviewed physical trials required")
    seen = set()
    seen_video = set()
    completed = 0
    for trial in trials:
        if (trial.get("safe") is not True or trial.get("intervention") is not False
                or not isinstance(trial.get("video_reference"), str)
                or not trial["video_reference"].strip()
                or type(trial.get("complete")) is not bool):
            raise ValueError("Unsafe, intervened or unreviewed trial")
        trace = (root.parent / trial["trace"]).resolve()
        # Hash and replay the same bytes, not two separate file reads.
        content = trace.read_bytes()
        checksum = hashlib.sha256(content).hexdigest()
        video = trial["video_reference"].strip()
        if checksum != trial["sha256"] or checksum in seen or video in seen_video:
            raise ValueError("Reused or changed trace/video evidence")
        seen.add(checksum)
        seen_video.add(video)
        _review_trace(content.decode("utf-8"))
        completed += int(trial["complete"])
    if completed*10 < len(trials)*9:
        raise ValueError("Fewer than 90% complete runs")
    return manifest["aircraft_serial"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--calibration", required=True)
    parser.add_argument("--native-worker")
    parser.add_argument("--manifest")
    args = parser.parse_args()
    if args.manifest:
        print("Evidence checks passed for", check_release(
            args.manifest, args.profile, args.calibration, args.native_worker))
        print("Human review and organizer permission are still required.")
    else:
        print(json.dumps(fingerprint(args.profile, args.calibration, args.native_worker), indent=2))


if __name__ == "__main__":
    main()

