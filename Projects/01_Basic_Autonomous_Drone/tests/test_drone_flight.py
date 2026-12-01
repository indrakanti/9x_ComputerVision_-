import pytest

from dronevision.flight import MockDrone, first_flight, make_drone


def test_mock_mission() -> None:
    drone = make_drone()
    assert isinstance(drone, MockDrone)
    first_flight(drone)
    assert drone.commands == ["connect", "takeoff", "forward 50", "land", "end"]
    assert not drone.airborne
    assert not drone.connected


def test_low_battery() -> None:
    drone = MockDrone(20)
    with pytest.raises(RuntimeError, match="Battery"):
        first_flight(drone)
    assert drone.commands == ["connect", "end"]


def test_invalid_distance() -> None:
    drone = MockDrone()
    with pytest.raises(ValueError):
        first_flight(drone, 10)
    assert drone.commands == []


def test_failure_lands() -> None:
    class FailingDrone(MockDrone):
        def move_forward(self, distance: int) -> None:
            raise RuntimeError("Simulated failure")

    drone = FailingDrone()
    with pytest.raises(RuntimeError, match="Simulated"):
        first_flight(drone)
    assert drone.commands == ["connect", "takeoff", "land", "end"]
    assert not drone.airborne


def test_uncertain_takeoff_attempt_lands() -> None:
    class FailingDrone(MockDrone):
        def takeoff(self) -> None:
            super().takeoff()
            raise TimeoutError("No response")

    drone = FailingDrone()
    with pytest.raises(TimeoutError):
        first_flight(drone)
    assert drone.commands == ["connect", "takeoff", "land", "end"]
