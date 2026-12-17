"""Review physical evidence before permitting the experimental hands-off host."""
import argparse
import hashlib
import json
from pathlib import Path

from dronevision.flight_observer import FlightObserver, parse_state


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
    observer = FlightObserver()
    last = -1.0
    previous_truth = None
    truth_at = -1.0
    takeoff = land = False
    air_confirmed = ground_confirmed = False
    worst_latency = 0.0
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        at = float(row["at"])
        if not last < at:
            raise ValueError("Trace times must increase strictly")
        last = at
        if "command" in row:
            name = row["command"]
            if name == "takeoff" and not takeoff:
                takeoff = True
            elif name == "land" and takeoff and not land:
                land = True
            else:
                raise ValueError("Unexpected/repeated transition in trace")
            observer.command(name, at)
            continue
        truth = row["truth"]
        if truth not in ("GROUND", "AIRBORNE", "UNKNOWN"):
            raise ValueError("Independent annotation required")
        if truth != previous_truth:
            truth_at = at
            previous_truth = truth
        sample = parse_state(row["packet"].encode("ascii"), at)
        result = observer.update(at, sample)
        if result.flight != "UNKNOWN" and result.flight != truth:
            raise ValueError("False positive flight-state evidence")
        if takeoff and not land and result.flight == "AIRBORNE" and not air_confirmed:
            air_confirmed = True
            worst_latency = max(worst_latency, at-truth_at)
        if land and result.flight == "GROUND" and not ground_confirmed:
            ground_confirmed = True
            worst_latency = max(worst_latency, at-truth_at)
    if not (takeoff and land and air_confirmed and ground_confirmed and worst_latency <= 2):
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
    completed = 0
    for trial in trials:
        if (trial.get("safe") is not True or trial.get("intervention") is not False
                or not isinstance(trial.get("video_reference"), str)
                or not trial["video_reference"].strip()
                or type(trial.get("complete")) is not bool):
            raise ValueError("Unsafe, intervened or unreviewed trial")
        trace = (root.parent / trial["trace"]).resolve()
        checksum = sha(trace)
        if checksum != trial["sha256"] or checksum in seen:
            raise ValueError("Reused or changed trace evidence")
        seen.add(checksum)
        review_trace(trace)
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
