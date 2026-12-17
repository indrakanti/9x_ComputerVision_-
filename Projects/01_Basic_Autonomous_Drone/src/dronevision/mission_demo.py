"""Replay deterministic mission intents and faults, without a drone."""
import argparse

from dronevision.mission import Evidence, Mission, Sample, Waypoint, load_route

ROUTE = (Waypoint("marker", 7), Waypoint("yellow"), Waypoint("marker", 8))


def run(route=ROUTE):
    rows = []

    def add(name, decision):
        rows.append((name, decision.state, decision.waypoint, decision.action, decision.reason))

    def feed(m, name, seq, action=None, landmark=None, hazard="OBSERVE"):
        now = seq / 10 + 0.01
        ev = Evidence(landmark or m.expected, action) if action is not None else None
        add(name, m.update(now, Sample(seq, now-0.01, hazard, ev)))

    m = Mission(route)
    add("nominal", m.start(0))
    seq = 0
    for _ in route:
        for action in ("APPROACH", "APPROACH", "LEFT", "ARRIVED", "ARRIVED"):
            seq += 1
            feed(m, "nominal", seq, action)
    add("nominal", m.update(seq/10+0.1))
    m = Mission(route)
    add("recovery", m.start(0))
    for i, action in enumerate(("APPROACH", "APPROACH", "ARRIVED", None,
                                "APPROACH", "APPROACH", "ARRIVED", "ARRIVED"), 1):
        feed(m, "recovery", i, action)
    m = Mission(route)
    m.start(0)
    wrong = Waypoint("marker", 49) if route[0] != Waypoint("marker", 49) else Waypoint("yellow")
    feed(m, "wrong", 1, "ARRIVED", wrong)
    feed(m, "wrong", 2, "ARRIVED", wrong)
    feed(m, "hazard", 3, hazard="STOP_RED")
    feed(m, "hazard", 4, "APPROACH")
    m = Mission(route, recovery_timeout=1)
    m.start(0)
    feed(m, "timeout", 1, "APPROACH")
    feed(m, "timeout", 2, "APPROACH")
    feed(m, "timeout", 3)
    add("timeout", m.update(1.4))
    m = Mission(route)
    m.start(0)
    feed(m, "duplicate", 1, "APPROACH")
    feed(m, "duplicate", 1, "APPROACH")
    feed(m, "duplicate", 2, "APPROACH")
    add("clock", m.update(0))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("route", nargs="?")
    args = parser.parse_args()
    for row in run(load_route(args.route) if args.route else ROUTE):
        print(",".join(map(str, row)))


if __name__ == "__main__":
    main()
