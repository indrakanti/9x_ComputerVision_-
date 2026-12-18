"""Deterministic fault injection; there is no aircraft connection."""
from dataclasses import replace

from dronevision.safety import RC, Request, Status, Supervisor


def healthy(t, seq, flight="AIRBORNE"):
    return Status(80, t, t, flight, seq, t, True, True, True)


def scenarios():
    """Yield tagged decisions; simulated clock, telemetry and camera metadata."""
    sup = Supervisor()
    yield "low_preflight", sup.update(
        0, replace(healthy(0, 1, "GROUND"), battery=39), Request("TAKEOFF")
    )
    yield "takeoff", sup.update(1, healthy(1, 2, "GROUND"), Request("TAKEOFF"))
    yield "await_airborne", sup.update(2, replace(healthy(2, 3), telemetry_at=1))
    yield "airborne", sup.update(3, healthy(3, 4))
    yield "clamp", sup.update(4, healthy(4, 5), Request("MOVE", RC(-90, 100, 0, 50)))
    yield "invalid_rc", sup.update(5, healthy(5, 6), Request("MOVE", RC(101)))
    yield "land", sup.update(6, healthy(6, 7), Request("LAND"))
    yield "old_ground", sup.update(7, replace(healthy(7, 8, "GROUND"), telemetry_at=6))
    yield "ground", sup.update(8, healthy(8, 9, "GROUND"))
    yield "no_rearm", sup.update(9, healthy(9, 10, "GROUND"), Request("TAKEOFF"))

    for scenario in ("link", "frame", "battery", "landing_area", "transport", "timeout", "clock"):
        sup = Supervisor()
        sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
        sup.update(1, healthy(1, 2))
        if scenario == "link":
            yield "link_lost", sup.update(2, replace(healthy(2, 3), link_at=0))
            yield "link_return", sup.update(3, healthy(3, 4))
            yield "link_wait", sup.update(4, healthy(4, 5))
        elif scenario == "frame":
            yield "frame_hold", sup.update(2, healthy(2, 2), Request("MOVE", RC(forward=20)))
            yield "frame_land", sup.update(3, healthy(3, 2))
        elif scenario == "battery":
            yield "battery_land", sup.update(2, replace(healthy(2, 3), battery=25))
        elif scenario == "landing_area":
            yield "area_lost", sup.update(2, replace(healthy(2, 3), landing_ok=False))
        elif scenario == "transport":
            sup.update(2, healthy(2, 3), Request("LAND"))
            yield "transport_fault", sup.update(3, replace(healthy(3, 4), transport_fault=True))
            yield "transport_ground", sup.update(
                4, replace(healthy(4, 5, "GROUND"), transport_fault=True))
        elif scenario == "timeout":
            sup.update(2, healthy(2, 3), Request("LAND"))
            yield "land_timeout", sup.update(7, healthy(7, 4))
        else:
            yield "clock_fault", sup.update(0, healthy(0, 3))

    sup = Supervisor()
    sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
    yield "stale_takeoff", sup.update(2, replace(healthy(2, 2), flight_observed_at=.1))
    yield "fresh_takeoff", sup.update(2.25, healthy(2.25, 3))
    yield "air_age_boundary", sup.update(
        3.25, replace(healthy(3.25, 4), flight_observed_at=2.25), Request("MOVE", RC(0, 10)))
    yield "stale_active", sup.update(
        3.5, replace(healthy(3.5, 5), flight_observed_at=2.25), Request("MOVE", RC(0, 10)))
    yield "stale_ground", sup.update(
        5, replace(healthy(5, 6, "GROUND"), flight_observed_at=3.75))
    yield "ground_age_boundary", sup.update(
        5.5, replace(healthy(5.5, 7, "GROUND"), flight_observed_at=4.5))

    sup = Supervisor()
    sup.update(0, healthy(0, 1, "GROUND"), Request("TAKEOFF"))
    sup.update(1, healthy(1, 2))
    sup.update(2, healthy(2, 3), Request("LAND"))
    yield "late_ground", sup.update(7, healthy(7, 4, "GROUND"))
    yield "late_ground_latched", sup.update(8, healthy(8, 5, "GROUND"), Request("TAKEOFF"))


def main():
    for name, d in scenarios():
        r = d.rc
        print(f"{name},{d.state},{d.action},{d.reason},"
              f"{r.lateral},{r.forward},{r.vertical},{r.yaw}")


if __name__ == "__main__":
    main()

