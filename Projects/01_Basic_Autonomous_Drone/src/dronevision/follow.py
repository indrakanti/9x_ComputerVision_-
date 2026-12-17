"""Camera-independent three-bin steering. No network or flight side effects."""

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class Observation:
    x: float
    width: int
    coverage: float
    clipped: bool = False


@dataclass(frozen=True)
class Advice:
    action: str = "HOLD"
    lateral: int = 0
    forward: int = 0


def normalized_error(x: float, width: int) -> float:
    """Pixel centers map into [-1, 1]; positive means target on the right."""
    if width < 1 or not isfinite(x) or not 0 <= x <= width - 1:
        raise ValueError("Invalid image coordinate")
    return 2 * (x + 0.5) / width - 1


def bin_for(x: float, width: int) -> str:
    normalized_error(x, width)
    if 3 * (x + 0.5) < width:
        return "LEFT"
    if 3 * (x + 0.5) >= 2 * width:
        return "RIGHT"
    return "CENTER"


class Follower:
    """Require consecutive matching motion requests; halt immediately otherwise."""

    def __init__(self, stop_percent: float = 30.0, confirmations: int = 2):
        if not isfinite(stop_percent) or not 0 < stop_percent <= 100:
            raise ValueError("Invalid stop percentage")
        if confirmations < 1:
            raise ValueError("Invalid confirmation count")
        self.stop_percent = stop_percent
        self.confirmations = confirmations
        self.reset()

    def reset(self) -> None:
        self._pending = "HOLD"
        self._count = 0

    def update(self, obs: Observation | None) -> Advice:
        if obs is None or obs.clipped or not (
            isfinite(obs.coverage) and 0 < obs.coverage <= 100
            and obs.width >= 1 and isfinite(obs.x) and 0 <= obs.x <= obs.width - 1
        ):
            self.reset()
            return Advice()
        if obs.coverage >= self.stop_percent:
            self.reset()
            return Advice("STOP")
        direction = bin_for(obs.x, obs.width)
        if direction != self._pending:
            self._pending, self._count = direction, 0
        self._count = min(self._count + 1, self.confirmations)
        if self._count < self.confirmations:
            return Advice()
        if direction == "LEFT":
            return Advice("LEFT", lateral=-15)
        if direction == "RIGHT":
            return Advice("RIGHT", lateral=15)
        return Advice("FORWARD", forward=15)
