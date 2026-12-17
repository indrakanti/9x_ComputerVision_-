"""Offline reference: Fault injection and cross-language parity."""
from dronevision.safety_demo import scenarios


def main():
    decisions = dict(scenarios())
    for name, expected in (("transport_fault", "OPERATOR_REQUIRED"),
                           ("land_timeout", "OPERATOR_REQUIRED")):
        decision = decisions[name]
        assert decision.action == expected
        print(name, decision)


if __name__ == "__main__":
    main()
