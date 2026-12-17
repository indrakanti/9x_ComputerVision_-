"""Hands-off orchestration shared by the Python and native leader engines."""
from dataclasses import dataclass

from dronevision.flight_observer import FlightObserver, parse_state
from dronevision.safety import Status


@dataclass(frozen=True)
class Permit:
    """One preflight approval for an externally supervised bounded course.

    This is a run-level permit, not a simulated periodic operator heartbeat.
    Hardware callers must first check the physical qualification manifest.
    """
    operator: bool
    clearance: bool
    landing: bool


class HandsOffSession:
    def __init__(self, engine, permit: Permit):
        self.engine = engine
        self.permit = permit
        self.observer = FlightObserver()
        self.start_used = False
        self.abort = False
        self.state = "DISARMED"
        self.sent_takeoff = self.sent_land = False

    def tick(self, now, telemetry_at, packet, frame_sequence, frame_at, image,
             start=False, stop=False, transport_fault=False):
        sample = None
        try:
            if packet is not None:
                sample = parse_state(packet, telemetry_at)
        except (ValueError, UnicodeError):
            pass
        flight = self.observer.update(now, sample)
        self.abort |= stop
        start = start and not self.start_used and not self.abort
        if start:
            self.start_used = True
        s = Status(sample.battery if sample else -1,
                   telemetry_at if sample else -1,
                   telemetry_at if sample else -1,
                   flight.flight, frame_sequence, frame_at,
                   self.permit.operator, self.permit.clearance,
                   self.permit.landing, self.abort, transport_fault, flight.at)
        result = self.engine.step(now, s, start, image)
        state, action, _, _, _, cmd = result
        self.state = state
        # Defense in depth: no manual or retry command path after start.
        if cmd == "takeoff" and (not start or self.sent_takeoff or self.abort):
            raise RuntimeError("Unexpected takeoff intent")
        if cmd == "land" and (not self.sent_takeoff or self.sent_land):
            raise RuntimeError("Unexpected landing intent")
        if cmd.startswith("rc ") and (not self.sent_takeoff or self.sent_land
                                      or self.abort or state != "ACTIVE"):
            raise RuntimeError("Unexpected RC intent")
        if self.abort and action == "TAKEOFF":
            raise RuntimeError("Takeoff after abort")
        return result

    def sent(self, command, now):
        """Called only after actual transport send, not before and not on ACK."""
        if command == "takeoff":
            self.observer.command(command, now)
            self.sent_takeoff = True
        elif command == "land":
            self.observer.command(command, now)
            self.sent_land = True
