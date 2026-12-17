"""Offline reference: Battery, video and link watchdogs."""
from dronevision.safety_demo import scenarios


def main():
    decisions = dict(scenarios())
    for name, expected in (("frame_hold", "HOLD"), ("frame_land", "LAND")):
        decision = decisions[name]
        assert decision.action == expected
        print(name, decision)


if __name__ == "__main__":
    main()
