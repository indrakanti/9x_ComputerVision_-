"""Integrated mission/safety/command pipeline. No hardware dependencies."""
from dataclasses import dataclass
from math import isfinite

from dronevision.mission import Decision, Mission, Sample, Waypoint
from dronevision.safety import Limits, Request, SafetyDecision, Status, Supervisor, mission_request


@dataclass(frozen=True)
class Tick:
    mission: Decision
    safety: SafetyDecision


def command_for(d: SafetyDecision) -> str:
    """Map only supervised intents, never raw perception, to Tello SDK commands."""
    if d.action == "TAKEOFF" and d.state == "TAKING_OFF":
        return "takeoff"
    if d.action == "LAND" and d.state == "LANDING":
        return "land"
    if d.state == "ACTIVE" and d.action == "HOLD":
        return "rc 0 0 0 0"
    if d.state == "ACTIVE" and d.action == "RC":
        r = d.rc.bounded(100)
        return f"rc {r.lateral} {r.forward} {r.vertical} {r.yaw}"
    return ""


class Controller:
    def __init__(self, route: tuple[Waypoint, ...], limits: Limits | None = None):
        self.mission = Mission(route)
        self.supervisor = Supervisor(limits)
        self.state = "DISARMED"
        self.decision = Decision("IDLE", 0)

    @property
    def expected(self) -> Waypoint | None:
        return self.mission.expected

    def tick(self, now: float, status: Status, sample: Sample | None = None,
             start: bool = False) -> Tick:
        request = Request()
        if self.state == "DISARMED" and start:
            request = Request("TAKEOFF")
        if self.state == "ACTIVE" and isfinite(now) and now >= 0:
            if self.decision.state == "IDLE":
                self.decision = self.mission.start(now)
            # Never use mismatched metadata, even if each observation is valid alone.
            if sample is not None and (sample.sequence != status.frame_sequence
                                       or sample.capture != status.frame_at):
                sample = None
            self.decision = self.mission.update(now, sample)
            request = mission_request(self.decision)
        decision = self.supervisor.update(now, status, request)
        self.state = decision.state
        return Tick(self.decision, decision)
