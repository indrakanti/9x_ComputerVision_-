"""Deterministic mission planning. Intent only; no aircraft transport."""
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

from dronevision.frame_health import FrameGate


@dataclass(frozen=True)
class Waypoint:
    kind: str
    marker_id: int = -1


def validate_route(route: tuple[Waypoint, ...]) -> None:
    if not 1 <= len(route) <= 32 or len(set(route)) != len(route):
        raise ValueError("Route must have 1–32 unique landmarks")
    for w in route:
        if not ((w.kind == "marker" and 0 <= w.marker_id < 50)
                or (w.kind == "yellow" and w.marker_id == -1)):
            raise ValueError("Invalid landmark")


def load_route(path: str | Path) -> tuple[Waypoint, ...]:
    route = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        if words == ["yellow"]:
            route.append(Waypoint("yellow"))
        elif (len(words) == 2 and words[0] == "marker"
              and words[1].isascii() and words[1].isdigit() and len(words[1]) <= 2):
            route.append(Waypoint("marker", int(words[1])))
        else:
            raise ValueError(f"Invalid route line: {line}")
    result = tuple(route)
    validate_route(result)
    return result


@dataclass(frozen=True)
class Evidence:
    landmark: Waypoint
    action: str


@dataclass(frozen=True)
class Sample:
    sequence: int
    capture: float
    hazard: str
    evidence: Evidence | None = None


@dataclass(frozen=True)
class Decision:
    state: str
    waypoint: int
    action: str = "HOLD"
    reason: str = ""


class Mission:
    def __init__(self, route: tuple[Waypoint, ...], mission_timeout: float = 90,
                 waypoint_timeout: float = 20, recovery_timeout: float = 3):
        self.route = tuple(route)
        validate_route(self.route)
        if not all(isfinite(t) and t > 0 for t in (
                mission_timeout, waypoint_timeout, recovery_timeout)):
            raise ValueError("Invalid mission deadlines")
        self.mission_timeout = mission_timeout
        self.waypoint_timeout = waypoint_timeout
        self.recovery_timeout = recovery_timeout
        self.gate = FrameGate()
        self.state = "IDLE"
        self.index = 0
        self.confirm = 0
        self.start_time = self.waypoint_time = self.last_now = 0.0
        self.recover_time = 0.0
        self.reason = ""

    @property
    def expected(self) -> Waypoint | None:
        return self.route[self.index] if self.index < len(self.route) else None

    def decision(self, action="HOLD", reason="") -> Decision:
        return Decision(self.state, self.index, action, reason)

    def start(self, now: float) -> Decision:
        if self.state != "IDLE" or not isfinite(now) or now < 0:
            raise ValueError("Invalid mission start")
        self.start_time = self.waypoint_time = self.last_now = now
        self.state = "ACQUIRE"
        return self.decision(reason="started")

    def abort(self, reason: str) -> Decision:
        self.state = "ABORTED"
        self.reason = reason
        return self.decision(reason=reason)

    def missing(self, now: float, reason: str) -> Decision:
        self.confirm = 0
        if self.state in ("TRACK", "VERIFY"):
            self.state = "RECOVER"
            self.recover_time = now
        return self.decision(reason=reason)

    def update(self, now: float, sample: Sample | None = None) -> Decision:
        if self.state == "COMPLETE":
            return self.decision("LAND_REQUEST", "route_complete")
        if self.state == "ABORTED":
            return self.decision(reason=self.reason)
        if self.state == "IDLE":
            return self.decision(reason="not_started")
        if not isfinite(now) or now < self.last_now:
            return self.abort("clock_invalid")
        self.last_now = now
        if now - self.start_time >= self.mission_timeout:
            return self.abort("mission_timeout")
        if now - self.waypoint_time >= self.waypoint_timeout:
            return self.abort("waypoint_timeout")
        if self.state == "RECOVER" and now - self.recover_time >= self.recovery_timeout:
            return self.abort("recovery_timeout")
        if sample is None or not self.gate.accept(sample.sequence, sample.capture, now):
            return self.missing(now, "frame_invalid")
        if sample.hazard in ("STOP_RED", "STOP_EXPANSION"):
            return self.abort("hazard")
        if sample.hazard != "OBSERVE":
            return self.missing(now, "perception_unavailable")
        evidence = sample.evidence
        if evidence is None or evidence.landmark != self.expected or evidence.action not in (
                "LEFT", "RIGHT", "APPROACH", "ARRIVED"):
            return self.missing(now, "target_invalid")
        if self.state in ("ACQUIRE", "RECOVER"):
            self.confirm += 1
            if self.confirm >= 2:
                self.state = "TRACK"
                self.confirm = 0
                return self.decision(reason="acquired")
            return self.decision(reason="confirm_acquire")
        if evidence.action == "ARRIVED":
            self.state = "VERIFY"
            self.confirm += 1
            if self.confirm < 2:
                return self.decision(reason="confirm_arrival")
            self.index += 1
            self.confirm = 0
            if self.expected is None:
                self.state = "COMPLETE"
                return self.decision("LAND_REQUEST", "route_complete")
            self.state = "ACQUIRE"
            self.waypoint_time = now
            return self.decision(reason="waypoint_complete")
        self.state = "TRACK"
        self.confirm = 0
        return self.decision(evidence.action, "tracking")
