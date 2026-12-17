"""Bounded offline PID steering; no drone transport."""
from dataclasses import dataclass
from math import floor, isfinite

from dronevision.follow import Advice, Observation, normalized_error


@dataclass(frozen=True)
class Gains:
    kp: float = 30.0
    ki: float = 5.0
    kd: float = 4.0
    limit: float = 20.0
    integral_limit: float = 2.0

    def __post_init__(self):
        if not all(isfinite(v) and 0 <= v <= 100 for v in (self.kp, self.ki, self.kd)):
            raise ValueError("Invalid gains")
        if not (isfinite(self.limit) and 1 <= self.limit <= 100):
            raise ValueError("Invalid output limit")
        if not (isfinite(self.integral_limit) and 0 <= self.integral_limit <= 10):
            raise ValueError("Invalid integral limit")


def clamp(value: float, limit: float) -> float:
    return max(-limit, min(limit, value))


def valid_dt(dt: float) -> bool:
    return isfinite(dt) and 0.01 <= dt <= 0.25


class PID:
    def __init__(self, gains: Gains | None = None):
        self.gains = Gains() if gains is None else gains
        self.reset()

    def reset(self):
        self.integral = 0.0
        self.previous: float | None = None

    def step(self, error: float, dt: float) -> float:
        if not valid_dt(dt) or not isfinite(error) or abs(error) > 1:
            self.reset()
            raise ValueError("Invalid error or sample interval")
        g = self.gains
        derivative = 0.0 if self.previous is None else (error - self.previous) / dt
        proposed = clamp(self.integral + error * dt, g.integral_limit)
        raw = g.kp * error + g.ki * proposed + g.kd * derivative
        # Conditional integration: don't wind up further into saturation.
        if not ((raw > g.limit and error > 0) or (raw < -g.limit and error < 0)):
            self.integral = proposed
        self.previous = error
        return clamp(g.kp * error + g.ki * self.integral + g.kd * derivative, g.limit)


def rounded(value: float) -> int:
    """Round halves away from zero, consistently with C++ std::round."""
    return int(floor(value + 0.5)) if value >= 0 else -int(floor(-value + 0.5))


class SmoothFollower:
    """Lateral PID with center deadband, bounded slew and stop/loss override."""

    def __init__(self, gains: Gains | None = None):
        self.pid = PID(gains)
        self.reset()

    def reset(self):
        self.pid.reset()
        self.confirmed = False
        self.lateral = 0.0

    def update(self, obs: Observation | None, dt: float) -> Advice:
        if not valid_dt(dt) or obs is None or obs.clipped or not (
            isfinite(obs.coverage) and 0 < obs.coverage <= 100
            and obs.width >= 1 and isfinite(obs.x) and 0 <= obs.x <= obs.width - 1
        ):
            self.reset()
            return Advice()
        if obs.coverage >= 30:
            self.reset()
            return Advice("STOP")
        if not self.confirmed:
            self.confirmed = True
            return Advice()
        error = normalized_error(obs.x, obs.width)
        if abs(error) <= 0.08:
            self.pid.reset()
            desired = 0.0
        else:
            desired = self.pid.step(error, dt)
        self.lateral += clamp(desired - self.lateral, 80 * dt)
        lateral = rounded(self.lateral)
        if lateral:
            return Advice("RIGHT" if lateral > 0 else "LEFT", lateral=lateral)
        if abs(error) <= 0.08 and self.lateral == 0:
            return Advice("FORWARD", forward=10)
        return Advice()
