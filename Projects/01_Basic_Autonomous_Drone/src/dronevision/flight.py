"""Small flight interface shared by mock and real Tello."""
from typing import Protocol


class Drone(Protocol):
    def connect(self) -> None: ...
    def get_battery(self) -> int: ...
    def takeoff(self) -> None: ...
    def move_forward(self, distance: int) -> None: ...
    def land(self) -> None: ...
    def end(self) -> None: ...


class MockDrone:
    """Command recorder, not a physics simulator."""

    def __init__(self, battery: int = 80) -> None:
        self.battery = battery
        self.commands: list[str] = []
        self.connected = False
        self.airborne = False

    def connect(self) -> None:
        self.connected = True
        self.commands.append("connect")

    def get_battery(self) -> int:
        if not self.connected:
            raise RuntimeError("Connect first")
        return self.battery

    def takeoff(self) -> None:
        if not self.connected or self.airborne:
            raise RuntimeError("Invalid takeoff state")
        self.airborne = True
        self.commands.append("takeoff")

    def move_forward(self, distance: int) -> None:
        if not self.airborne or not 20 <= distance <= 500:
            raise ValueError("Require airborne state and 20–500 cm")
        self.commands.append(f"forward {distance}")

    def land(self) -> None:
        self.airborne = False
        self.commands.append("land")

    def end(self) -> None:
        self.connected = False
        self.commands.append("end")


def first_flight(drone: Drone, distance: int = 50) -> None:
    """Perform a supervised demonstration with best-effort landing on failure."""
    if not 20 <= distance <= 50:
        raise ValueError("First-flight distance must be 20–50 cm")
    attempted_takeoff = False
    try:
        drone.connect()
        if not 30 <= drone.get_battery() <= 100:
            raise RuntimeError("Battery below training threshold or invalid")
        attempted_takeoff = True
        drone.takeoff()
        drone.move_forward(distance)
    finally:
        try:
            if attempted_takeoff:
                drone.land()
        finally:
            drone.end()


def make_drone(real: bool = False) -> Drone:
    if real:
        from djitellopy import Tello

        return Tello()
    return MockDrone()
