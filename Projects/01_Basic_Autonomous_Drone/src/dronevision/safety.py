"""Independent, offline flight-intent supervisor. No SDK or sockets."""
from dataclasses import dataclass, field
from math import isfinite

from dronevision.frame_health import FrameGate
from dronevision.mission import Decision


@dataclass(frozen=True)
class Limits:
    takeoff_battery: int = 40
    land_battery: int = 25
    telemetry_age: float = 1.0
    frame_age: float = 0.25
    frame_loss: float = 1.0
    transition_timeout: float = 5.0
    flight_timeout: float = 120.0
    max_rc: int = 20

    def __post_init__(self):
        if not (0 <= self.land_battery < self.takeoff_battery <= 100
                and 1 <= self.max_rc <= 100):
            raise ValueError("Invalid safety limits")
        if not all(isfinite(x) and x > 0 for x in (
                self.telemetry_age, self.frame_age, self.frame_loss,
                self.transition_timeout, self.flight_timeout)):
            raise ValueError("Invalid time limits")


@dataclass(frozen=True)
class RC:
    lateral: int = 0
    forward: int = 0
    vertical: int = 0
    yaw: int = 0

    def bounded(self, limit: int) -> "RC":
        if not isinstance(limit, int) or not 1 <= limit <= 100:
            raise ValueError("Invalid RC limit")
        values = (self.lateral, self.forward, self.vertical, self.yaw)
        if any(not isinstance(x, int) or not -100 <= x <= 100 for x in values):
            raise ValueError("Invalid RC input")
        return RC(*(max(-limit, min(limit, x)) for x in values))


@dataclass(frozen=True)
class Request:
    action: str = "HOLD"
    rc: RC = field(default_factory=RC)


@dataclass(frozen=True)
class Status:
    """All times in the same monotonic domain; GROUND is an observation, not an ACK.

    If flight_observed_at is None, the caller asserts that flight was observed
    at telemetry_at (e.g. a synchronous offline sample). Hardware adapters
    must supply the actual independent observation time, including -1 if unknown.
    """
    battery: int
    telemetry_at: float
    link_at: float
    flight: str
    frame_sequence: int
    frame_at: float
    operator_ok: bool = False
    clearance_ok: bool = False
    landing_ok: bool = False
    abort: bool = False
    transport_fault: bool = False
    flight_observed_at: float | None = None


def timestamp_fresh(timestamp: float, now: float, age: float) -> bool:
    return isfinite(timestamp) and isfinite(now) and 0 <= timestamp <= now <= timestamp+age


def dispatch_inputs_fresh(now: float, status: Status, limits: Limits) -> bool:
    """Recheck timestamps at live dispatch, not merely at controller evaluation."""
    observed = status.flight_observed_at
    return (observed is not None
            and timestamp_fresh(observed, now, limits.telemetry_age)
            and timestamp_fresh(status.telemetry_at, now, limits.telemetry_age)
            and timestamp_fresh(status.link_at, now, limits.telemetry_age)
            and timestamp_fresh(status.frame_at, now, limits.frame_age))


@dataclass(frozen=True)
class SafetyDecision:
    state: str
    action: str
    reason: str
    rc: RC = field(default_factory=RC)


def mission_request(decision: Decision) -> Request:
    if decision.state in ("COMPLETE", "ABORTED"):
        return Request("LAND")
    if decision.state == "TRACK":
        if decision.action == "LEFT":
            return Request("MOVE", RC(lateral=-10))
        if decision.action == "RIGHT":
            return Request("MOVE", RC(lateral=10))
        if decision.action == "APPROACH":
            return Request("MOVE", RC(forward=10))
    return Request()


class Supervisor:
    """One flight session; never auto-rearm or retry uncertain takeoff/landing."""

    def __init__(self, limits: Limits | None = None):
        self.limits = limits if limits is not None else Limits()
        self.gate = FrameGate(self.limits.frame_age)
        self.state = "DISARMED"
        self.last_now = -1.0
        self.transition_at = self.flight_at = 0.0
        self.loss_at: float | None = None
        self.land_sent = False
        self.land_command_at = -1.0
        self.reason = ""

    def emit(self, action: str, reason: str, rc: RC | None = None) -> SafetyDecision:
        return SafetyDecision(self.state, action, reason, rc if rc is not None else RC())

    def fault(self, reason: str) -> SafetyDecision:
        self.state, self.reason = "FAULT", reason
        return self.emit("OPERATOR_REQUIRED", reason)

    def fresh(self, timestamp: float, now: float) -> bool:
        return timestamp_fresh(timestamp, now, self.limits.telemetry_age)

    @staticmethod
    def observed(status: Status) -> float:
        return (status.telemetry_at if status.flight_observed_at is None
                else status.flight_observed_at)

    def landing(self, now: float, status: Status, link: bool,
                telemetry: bool) -> SafetyDecision:
        # The exclusive deadline applies to the decision time, not the packet time.
        if now-self.transition_at >= self.limits.transition_timeout:
            return self.fault("landing_unconfirmed")
        if (self.land_sent and telemetry and status.flight == "GROUND"
                and self.land_command_at < self.observed(status)
                and self.fresh(self.observed(status), now)):
            self.state = "LANDED"
            return self.emit("WAIT", "ground_confirmed")
        if not link or not status.landing_ok:
            return self.emit("OPERATOR_REQUIRED", "landing_link_or_area_unavailable")
        if not self.land_sent:
            self.land_sent = True
            self.land_command_at = now
            return self.emit("LAND", self.reason)
        if status.transport_fault:
            # A failed command response does not establish actual flight state.
            # Escalate without retrying or abandoning the bounded ground monitor.
            return self.emit("OPERATOR_REQUIRED", "transport_fault_await_ground")
        return self.emit("WAIT", "await_ground")

    def begin_landing(self, now: float, status: Status, link: bool,
                      telemetry: bool, reason: str) -> SafetyDecision:
        self.state, self.reason = "LANDING", reason
        self.transition_at = now
        self.land_sent = False
        return self.landing(now, status, link, telemetry)

    def update(self, now: float, status: Status, request: Request | None = None
               ) -> SafetyDecision:
        request = request if request is not None else Request()
        if self.state == "FAULT":
            return self.emit("OPERATOR_REQUIRED", self.reason)
        if self.state == "LANDED":
            return self.emit("WAIT", "ground_confirmed")
        if not isfinite(now) or now < 0 or now < self.last_now:
            return self.fault("clock_invalid")
        self.last_now = now
        link = self.fresh(status.link_at, now)
        telemetry = self.fresh(status.telemetry_at, now) and (
            isinstance(status.battery, int) and 0 <= status.battery <= 100
            and status.flight in ("GROUND", "AIRBORNE", "UNKNOWN")
        )
        observed_at = self.observed(status)
        flight_fresh = self.fresh(observed_at, now)
        frame = self.gate.accept(status.frame_sequence, status.frame_at, now)
        if self.state == "LANDING":
            return self.landing(now, status, link, telemetry)
        if self.state == "DISARMED":
            if telemetry and status.flight == "AIRBORNE":
                return self.begin_landing(now, status, link, telemetry, "unexpected_airborne")
            if request.action != "TAKEOFF":
                return self.emit("WAIT", "disarmed")
            if not (link and telemetry and frame and status.flight == "GROUND"
                    and flight_fresh
                    and status.battery >= self.limits.takeoff_battery and status.operator_ok
                    and status.clearance_ok and status.landing_ok
                    and not status.abort and not status.transport_fault):
                return self.emit("WAIT", "preflight_rejected")
            self.state = "TAKING_OFF"
            self.transition_at = self.flight_at = now
            return self.emit("TAKEOFF", "preflight_passed")
        reason = ""
        if status.abort or request.action in ("ABORT", "LAND"):
            reason = "requested_landing"
        elif status.transport_fault:
            reason = "transport_fault"
        elif not link:
            reason = "link_stale"
        elif not telemetry:
            reason = "telemetry_invalid"
        elif status.battery <= self.limits.land_battery:
            reason = "low_battery"
        elif not status.operator_ok or not status.clearance_ok or not status.landing_ok:
            reason = "supervision_or_clearance_lost"
        elif now-self.flight_at >= self.limits.flight_timeout:
            reason = "flight_timeout"
        if reason:
            return self.begin_landing(now, status, link, telemetry, reason)
        if self.state == "TAKING_OFF":
            if now-self.transition_at >= self.limits.transition_timeout:
                return self.begin_landing(now, status, link, telemetry, "takeoff_unconfirmed")
            if status.flight == "AIRBORNE" and flight_fresh and self.transition_at < observed_at:
                self.state = "ACTIVE"
                return self.emit("HOLD", "airborne_confirmed")
            return self.emit("WAIT", "await_airborne")
        if status.flight != "AIRBORNE" or not flight_fresh or observed_at <= self.flight_at:
            return self.begin_landing(now, status, link, telemetry, "flight_state_uncertain")
        if not frame:
            if self.loss_at is None:
                self.loss_at = now
            if now-self.loss_at >= self.limits.frame_loss:
                return self.begin_landing(now, status, link, telemetry, "frame_timeout")
            return self.emit("HOLD", "frame_invalid")
        self.loss_at = None
        if request.action == "HOLD":
            return self.emit("HOLD", "mission_hold")
        if request.action != "MOVE":
            return self.emit("HOLD", "intent_invalid")
        try:
            rc = request.rc.bounded(self.limits.max_rc)
        except ValueError:
            return self.emit("HOLD", "rc_invalid")
        return self.emit("RC", "bounded_motion", rc)

