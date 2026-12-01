import argparse

from dronevision.flight import MockDrone, first_flight, make_drone


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", action="store_true")
    parser.add_argument("--distance", type=int, default=50)
    args = parser.parse_args()
    drone = make_drone(args.real)
    first_flight(drone, args.distance)
    if isinstance(drone, MockDrone):
        print(", ".join(drone.commands))


if __name__ == "__main__":
    main()
