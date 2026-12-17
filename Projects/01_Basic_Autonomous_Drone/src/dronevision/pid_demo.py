"""Deterministic P/PID comparison and follower replay as CSV on stdout."""
from dronevision.follow import Observation
from dronevision.pid import PID, Gains, SmoothFollower


def simulate(gains: Gains) -> list[tuple[float, float]]:
    # Dimensionless first-order lateral plant with a small constant disturbance.
    controller = PID(gains)
    error, velocity = 0.7, 0.0
    trace = []
    for _ in range(160):
        command = controller.step(error, 0.1)
        trace.append((error, command))
        velocity += 0.25 * (command / 20 - velocity)
        error -= 0.1 * (velocity - 0.05)
    return trace


def replay():
    follower = SmoothFollower()
    right = Observation(80, 100, 5)
    center = Observation(49.5, 100, 10)
    near = Observation(49.5, 100, 30)
    frames = [right] * 5 + [None] + [right] * 3 + [center] * 4 + [near]
    return [follower.update(frame, 0.1) for frame in frames]


def main():
    print("mode,step,error,command,action,forward")
    for name, gains in (("P", Gains(30, 0, 0)), ("PID", Gains())):
        for i, (error, command) in enumerate(simulate(gains)):
            print(f"{name},{i},{error:.8f},{command:.8f},,0")
    for i, advice in enumerate(replay()):
        print(f"follow,{i},0,{advice.lateral},{advice.action},{advice.forward}")


if __name__ == "__main__":
    main()
