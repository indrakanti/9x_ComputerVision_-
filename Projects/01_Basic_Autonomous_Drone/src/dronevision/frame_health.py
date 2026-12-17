"""Camera-independent metadata watchdog for offline mission development."""
from math import isfinite


class FrameGate:
    def __init__(self, max_age: float = 0.25):
        if not isfinite(max_age) or max_age <= 0:
            raise ValueError("Invalid age limit")
        self.max_age = max_age
        self.reset()

    def reset(self):
        self.last_sequence = -1
        self.last_capture = -1.0
        self.last_now = -1.0

    def accept(self, sequence: int, capture: float, now: float) -> bool:
        """Timestamps must share a local monotonic clock, in seconds."""
        if (not isinstance(sequence, int) or sequence < 0
                or not isfinite(capture) or not isfinite(now)
                or capture < 0 or now < capture or now - capture > self.max_age
                or sequence <= self.last_sequence or capture <= self.last_capture
                or now < self.last_now):
            return False
        self.last_sequence, self.last_capture, self.last_now = sequence, capture, now
        return True
