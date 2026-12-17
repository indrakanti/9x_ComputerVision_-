"""Offline reference: Landing confirmation and latching."""
from dronevision.safety_demo import scenarios


def main():
    decisions = dict(scenarios())
    for name, expected in (("old_ground", "WAIT"), ("ground", "WAIT")):
        decision = decisions[name]
        assert decision.action == expected
        print(name, decision)


if __name__ == "__main__":
    main()
