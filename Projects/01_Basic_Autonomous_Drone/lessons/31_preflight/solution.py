"""Offline reference: Preflight checks and bounded motion."""
from dronevision.safety_demo import scenarios


def main():
    decisions = dict(scenarios())
    for name, expected in (("low_preflight", "WAIT"), ("takeoff", "TAKEOFF")):
        decision = decisions[name]
        assert decision.action == expected
        print(name, decision)


if __name__ == "__main__":
    main()
