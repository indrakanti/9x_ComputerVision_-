"""Generated images -> mission -> supervisor -> SDK command recorder."""
from dronevision.capstone import Controller, command_for
from dronevision.markers import synthetic_camera
from dronevision.mission_demo import ROUTE
from dronevision.mission_vision import sample_from_frames
from dronevision.mission_vision_demo import frame
from dronevision.safety import Status


def status(t, seq, flight="AIRBORNE", battery=80):
    return Status(battery, t, t, flight, seq, t, True, True, True, flight_observed_at=t)


def replay(hazard=False):
    controller = Controller(ROUTE)
    clock = 0
    yield controller.tick(0, status(0, 0, "GROUND"), start=True)
    yield controller.tick(.1, status(.1, 1))
    camera = synthetic_camera()
    seq = 1
    for waypoint in ROUTE:
        for near in (False, False, False, True, True):
            seq += 1
            clock = seq / 10
            image = frame(waypoint, near, hazard and seq == 4)
            sample = sample_from_frames(image.copy(), image, waypoint, camera, seq, clock)
            tick = controller.tick(clock, status(clock, seq), sample)
            yield tick
            if tick.safety.action == "LAND":
                yield controller.tick(clock+.1, status(clock+.1, seq+1, "GROUND"))
                return
    raise RuntimeError("Practice route did not request landing")


def line(name, tick):
    d, s = tick.mission, tick.safety
    return f"{name},{d.state},{d.waypoint},{s.state},{s.action},{s.reason},{command_for(s)}"


def main():
    for name, hazard in (("course", False), ("barrier", True)):
        for tick in replay(hazard):
            print(line(name, tick))


if __name__ == "__main__":
    main()
