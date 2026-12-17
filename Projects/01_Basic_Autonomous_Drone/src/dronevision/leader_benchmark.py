"""Repeatable scripted-observation evaluation, no physics or aircraft commands."""
import argparse
import json
import random

from dronevision.capstone import command_for
from dronevision.leader import LeaderController, LeaderSample, load_profile
from dronevision.safety import Status


def trial(profile, directions, fault=False):
    c = LeaderController(profile)
    points = [(0, True, False)]*4
    for side in directions:
        points += [(side*.55, True, False)]*2 + [(0, True, False)]*2
    points += [(0, False, False)] + [(0, True, False)]*2
    points += [(0, False, False)]*30 if fault else [(0, False, True)]*3
    commands = []
    correct = 0
    for i, (x, visible, finish) in enumerate(points):
        t = i/10
        s = Status(80, t, t, "GROUND" if i == 0 else "AIRBORNE",
                   i, t, True, True, True, flight_observed_at=t)
        d = c.tick(t, s, LeaderSample(i, t, x, 0, .02, visible, finish), i == 0)
        cmd = command_for(d.safety)
        commands.append(cmd)
        if x and d.safety.rc.yaw*x > 0:
            correct += 1
        if cmd == "land":
            return {"groups": len(directions), "fault_injected": fault,
                    "expected_terminal": d.mission.state == (
                        "ABORTED" if fault else "FINISH_REQUESTED"),
                    "signed_yaw_samples": correct, "expected_yaw_samples": 2*len(directions),
                    "takeoff_count": commands.count("takeoff"),
                    "land_count": commands.count("land"), "script_elapsed_s": t}
    return {"groups": len(directions), "fault_injected": fault, "expected_terminal": False}


def evaluate(profile, seeds=20):
    results = []
    for seed in range(seeds):
        rng = random.Random(seed)
        directions = [rng.choice((-1, 1)) for _ in range(3+seed%2)]
        result = trial(profile, directions, fault=seed%5 == 0)
        result["seed"] = seed
        results.append(result)
    return {"kind": "scripted_observation_not_physics", "trials": results,
            "passed": sum(r["expected_terminal"] and r["takeoff_count"] == 1
                          and r["land_count"] == 1
                          and r["signed_yaw_samples"] == r["expected_yaw_samples"]
                          for r in results)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", default="configs/leader_practice.txt")
    args = parser.parse_args()
    report = evaluate(load_profile(args.profile))
    print(json.dumps(report, indent=2))
    if report["passed"] != len(report["trials"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
