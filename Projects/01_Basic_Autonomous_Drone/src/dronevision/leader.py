"""Competition-style continuous leader following, independent of image and transport."""
from dataclasses import dataclass, fields
from math import isfinite
from pathlib import Path

from dronevision.capstone import Tick
from dronevision.frame_health import FrameGate
from dronevision.mission import Decision
from dronevision.pid import PID, Gains, rounded
from dronevision.safety import RC, Limits, Request, Status, Supervisor


@dataclass(frozen=True)
class Profile:
    target_kind: int = 0
    h_min: int = 22
    h_max: int = 45
    sat_min: int = 120
    val_min: int = 100
    marker_id: int = 7
    finish_id: int = 42
    min_area: int = 5
    desired_area: int = 80
    max_area: int = 160
    deadband: int = 100
    kp: int = 24
    ki: int = 2
    kd: int = 1
    forward: int = 12
    loss_ms: int = 2500
    run_seconds: int = 115

    def __post_init__(self):
        if any(type(getattr(self, f.name)) is not int for f in fields(self)):
            raise ValueError("Profile values must be integers")
        if not (self.target_kind in (0, 1) and 0 <= self.h_min <= 179
                and 0 <= self.h_max <= 179 and 1 <= self.sat_min <= 255
                and 1 <= self.val_min <= 255 and 0 <= self.marker_id < 50
                and 0 <= self.finish_id < 50 and self.marker_id != self.finish_id
                and 1 <= self.min_area < self.desired_area < self.max_area <= 500
                and 20 <= self.deadband <= 300 and 0 <= self.kp <= 50
                and 0 <= self.ki <= 10 and 0 <= self.kd <= 10 and 1 <= self.forward <= 20
                and 500 <= self.loss_ms <= 5000 and 10 <= self.run_seconds <= 115):
            raise ValueError("Profile out of training bounds")


def load_profile(path: str | Path) -> Profile:
    data = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        if (len(words) != 2 or words[0] in data or not words[1].isascii()
                or not words[1].isdigit() or len(words[1]) > 4):
            raise ValueError("Invalid profile line")
        data[words[0]] = int(words[1])
    if set(data) != {f.name for f in fields(Profile)}:
        raise ValueError("Profile must specify every field exactly once")
    return Profile(**data)


@dataclass(frozen=True)
class LeaderSample:
    sequence: int
    capture: float
    x: float = 0.0
    y: float = 0.0
    area: float = 0.0  # fraction in [0, 1], not pixels or range
    target: bool = False
    finish: bool = False
    hazard: bool = False


class LeaderController:
    def __init__(self, profile: Profile):
        self.p = profile
        self.supervisor = Supervisor(Limits(flight_timeout=profile.run_seconds))
        self.gate = FrameGate()
        self.pid = PID(Gains(profile.kp, profile.ki, profile.kd, 20, 1))
        self.state = "DISARMED"
        self.phase = "IDLE"
        self.confirm = self.end_count = 0
        self.loss_at = None
        self.previous_at = None

    def reset_tracking(self):
        self.confirm = 0
        self.previous_at = None
        self.pid.reset()

    def tick(self, now: float, s: Status, sample: LeaderSample | None = None,
             start: bool = False) -> Tick:
        p = self.p
        fresh = (sample is not None and sample.sequence == s.frame_sequence
                 and sample.capture == s.frame_at
                 and self.gate.accept(sample.sequence, sample.capture, now))
        valid = (fresh and sample.target and all(isfinite(v) for v in (
            sample.x, sample.y, sample.area)) and abs(sample.x) <= 1 and abs(sample.y) <= 1
            and p.min_area/1000 <= sample.area <= 1)
        request = Request()
        reason = "idle"
        if self.state == "DISARMED" and start and valid and not sample.hazard:
            request = Request("TAKEOFF")
        elif self.state == "ACTIVE":
            if fresh and sample.hazard:
                self.phase, reason = "ABORTED", "expansion_warning"
                request = Request("LAND")
            elif fresh and sample.finish:
                self.reset_tracking()
                self.end_count += 1
                self.phase, reason = "FINISH_VERIFY", "visual_finish"
                if self.end_count >= 3:
                    self.phase = "FINISH_REQUESTED"
                    request = Request("LAND")
            else:
                self.end_count = 0
                if not valid:
                    self.reset_tracking()
                    if self.loss_at is None:
                        self.loss_at = now
                    self.phase, reason = "LOST", "target_missing"
                    if now-self.loss_at >= p.loss_ms/1000:
                        self.phase, reason = "ABORTED", "target_timeout"
                        request = Request("LAND")
                else:
                    self.loss_at = None
                    self.confirm += 1
                    self.phase, reason = "ACQUIRE", "confirm_target"
                    dt = sample.capture-self.previous_at if self.previous_at is not None else .1
                    self.previous_at = sample.capture
                    if not .01 <= dt <= .25:
                        self.reset_tracking()
                    elif self.confirm >= 2:
                        self.phase, reason = "FOLLOW", "tracking"
                        if sample.area >= p.max_area/1000 or abs(sample.y) > .3:
                            self.pid.reset()
                            reason = "too_close_or_vertical_offset"
                        elif abs(sample.x) > p.deadband/1000:
                            yaw = rounded(self.pid.step(sample.x, dt))
                            request = Request("MOVE", RC(yaw=yaw))
                        else:
                            self.pid.reset()
                            if sample.area < p.desired_area/1000:
                                error = (p.desired_area/1000-sample.area)/(p.desired_area/1000)
                                speed = max(1, rounded(p.forward*error))
                                request = Request("MOVE", RC(forward=speed))
                            else:
                                reason = "range_band"
        d = self.supervisor.update(now, s, request)
        self.state = d.state
        return Tick(Decision(self.phase, 0, request.action, reason), d)
