"""Run a toy closed-loop simulation and a loss/reacquisition sequence."""

from dronevision.follow import Follower, Observation


def simulate(start_x: float = 85) -> list[str]:
    follower = Follower()
    x, coverage = start_x, 5.0
    trace = []
    for _ in range(30):
        advice = follower.update(Observation(x, 100, coverage))
        trace.append(advice.action)
        if advice.action == "STOP":
            return trace
        # Toy response: lateral motion changes apparent target location.
        x -= advice.lateral * 0.8
        coverage += advice.forward * 0.4
    raise RuntimeError("Simulation did not converge")


def replay() -> list[str]:
    follower = Follower()
    right = Observation(80, 100, 5)
    center = Observation(50, 100, 5)
    near = Observation(50, 100, 30)
    clipped = Observation(10, 100, 5, True)
    return [
        follower.update(obs).action
        for obs in (right, right, None, right, right, center, center, clipped, near)
    ]


def main() -> None:
    for trace in (simulate(85), simulate(15), replay()):
        print(",".join(trace))


if __name__ == "__main__":
    main()
