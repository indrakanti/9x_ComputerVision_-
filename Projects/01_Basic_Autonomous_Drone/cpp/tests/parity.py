import subprocess
import sys

from dronevision.flight import MockDrone, first_flight


def main() -> None:
    for distance, battery in [(20, 30), (50, 80), (10, 80), (50, 20)]:
        drone = MockDrone(battery)
        try:
            first_flight(drone, distance)
            success = True
        except (ValueError, RuntimeError):
            success = False
        result = subprocess.run(
            [sys.argv[1], str(distance), str(battery)],
            capture_output=True,
            text=True,
            check=False,
            timeout=10,
        )
        if (result.returncode == 0) != success:
            raise RuntimeError(f"Status mismatch: {distance}, {battery}")
        if success and result.stdout.splitlines() != drone.commands:
            raise RuntimeError("Command trace mismatch")
    print("Python/C++ parity: four cases passed")


if __name__ == "__main__":
    main()
