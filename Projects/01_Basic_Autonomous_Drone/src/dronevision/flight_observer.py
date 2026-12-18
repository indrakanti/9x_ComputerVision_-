"""Conservative flight-state candidate from independent-of-command-ACK SDK sensors.

Not a certified touchdown sensor. Qualification against independent ground truth
is mandatory before the label is used in the hands-off hardware host.
"""
from dataclasses import dataclass
from math import isfinite

MAX_PACKET_GAP = .3
MAX_SAMPLE_AGE = .35


@dataclass(frozen=True)
class Telemetry:
    at: float
    battery: int
    height: int
    tof: int
    vx: int
    vy: int
    vz: int
    motor_time: int


def parse_state(packet: bytes, at: float) -> Telemetry:
    """Strict SDK 2.0 integer fields; reject missing/duplicated/implausible values."""
    if not isfinite(at) or at < 0 or len(packet) > 2048:
        raise ValueError("Invalid state timestamp or size")
    values = {}
    required = ("bat", "h", "tof", "vgx", "vgy", "vgz", "time")
    for part in packet.decode("ascii").strip().split(";"):
        if not part:
            continue
        key, sep, value = part.partition(":")
        if key not in required:
            continue
        if (not sep or key in values or len(value) > 8
                or not value.removeprefix("-").isdigit()):
            raise ValueError("Malformed or duplicated state field")
        values[key] = int(value)
    if set(values) != set(required):
        raise ValueError("Incomplete state")
    b, h, tof, vx, vy, vz, motor = (values[k] for k in required)
    if not (0 <= b <= 100 and -20 <= h <= 300 and 0 <= tof <= 300
            and all(abs(v) <= 200 for v in (vx, vy, vz)) and 0 <= motor <= 86400):
        raise ValueError("State outside observer bounds")
    return Telemetry(at, b, h, tof, vx, vy, vz, motor)


@dataclass(frozen=True)
class Observation:
    flight: str = "UNKNOWN"
    at: float = -1.0


class FlightObserver:
    """One session. No state derived from takeoff/land responses or cached height."""

    def __init__(self):
        self.phase = "PRESTART"
        self.command_at = -1.0
        self.last = None
        self.streak_at = None
        self.streak_n = 0
        self.streak_motor = None
        self.baseline_motor = None
        self.result = Observation()

    def reset_streak(self):
        self.streak_at, self.streak_n, self.streak_motor = None, 0, None

    def command(self, name: str, at: float):
        if (not isfinite(at) or at < 0 or at < self.command_at
                or (self.last is not None and at < self.last.at)):
            raise ValueError("Invalid command timestamp")
        if name == "takeoff" and self.phase == "PRESTART" and self.result.flight == "GROUND":
            self.phase = "LAUNCH"
            self.baseline_motor = self.last.motor_time
        elif name == "land" and self.phase in ("LAUNCH", "FLIGHT"):
            self.phase = "LAND"
        else:
            raise ValueError("Unexpected or repeated flight command")
        self.command_at = at
        self.reset_streak()
        self.result = Observation()

    def invalidate(self):
        self.reset_streak()
        self.result = Observation()

    def update(self, now: float, sample: Telemetry | None) -> Observation:
        if (not isfinite(now) or sample is None or not 0 <= now-sample.at <= MAX_SAMPLE_AGE):
            self.invalidate()
            return self.result
        if self.last is not None:
            if sample.at == self.last.at:
                return self.result  # polling cached state never creates new evidence
            if sample.at < self.last.at or sample.motor_time < self.last.motor_time:
                self.invalidate()
                return self.result
            if sample.at-self.last.at > MAX_PACKET_GAP:
                self.invalidate()
            elif sample.at-self.last.at < .04:
                self.invalidate()
                self.last = sample
                return self.result
        self.last = sample
        if sample.at <= self.command_at:
            self.invalidate()
            return self.result
        ground = (abs(sample.height) <= 8 and sample.tof <= 20
                  and max(abs(sample.vx), abs(sample.vy), abs(sample.vz)) <= 3)
        air = (sample.height >= 30 and sample.tof >= 30
               and abs(sample.height-sample.tof) <= 30
               and self.baseline_motor is not None and sample.motor_time > self.baseline_motor)
        if self.phase in ("PRESTART", "LAND"):
            if not ground:
                self.invalidate()
                return self.result
            if self.streak_motor != sample.motor_time:
                self.invalidate()
            threshold, minimum, label = (1.2, 8, "GROUND")
        elif self.phase in ("LAUNCH", "FLIGHT"):
            if not air:
                self.invalidate()
                return self.result
            if self.phase == "FLIGHT" and self.result.flight == "AIRBORNE":
                self.result = Observation("AIRBORNE", sample.at)
                return self.result
            threshold, minimum, label = (.25, 3, "AIRBORNE")
        else:
            return self.result
        if self.streak_at is None:
            self.streak_at, self.streak_motor = sample.at, sample.motor_time
        self.streak_n += 1
        if self.streak_n >= minimum and sample.at-self.streak_at >= threshold:
            self.result = Observation(label, sample.at)
            if self.phase == "LAUNCH":
                self.phase = "FLIGHT"
        return self.result

