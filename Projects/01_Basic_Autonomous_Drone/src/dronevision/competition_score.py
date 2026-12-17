"""Practice score calculator; only a human judge can certify a course result."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Round:
    start: bool
    barriers: tuple[str, ...]  # observer-recorded: correct, wrong, missed
    end: bool
    reset: bool = False
    time_left: int | None = None

    def __post_init__(self):
        if len(self.barriers) not in (3, 4) or any(
            s not in ("correct", "wrong", "missed") for s in self.barriers
        ):
            raise ValueError("Expected three or four judge-observed barrier results")
        if any(type(v) is not bool for v in (self.start, self.end, self.reset)):
            raise ValueError("Protocol and reset flags must be booleans")
        if self.time_left is not None and (type(self.time_left) is not int
                or not 0 <= self.time_left <= 120 or self.score != self.maximum):
            raise ValueError("Time left is recorded only for a perfect run")

    @property
    def maximum(self):
        return 20 + 20*len(self.barriers)

    @property
    def score(self):
        points = {"correct": 20, "wrong": 10, "missed": 0}
        return 10*int(self.start)+sum(points[s] for s in self.barriers)+10*int(self.end) \
            -5*int(self.reset)


def two_rounds(first: Round, second: Round):
    """Return aggregate, best score, best perfect-run time; unresolved ties need rerun."""
    if len(first.barriers) != len(second.barriers):
        raise ValueError("Both rounds must use the same number of barrier groups")
    best = max(first.score, second.score)
    times = [r.time_left for r in (first, second)
             if r.score == best and r.time_left is not None]
    return (best+(first.score+second.score)/2)/2, best, max(times, default=None)
