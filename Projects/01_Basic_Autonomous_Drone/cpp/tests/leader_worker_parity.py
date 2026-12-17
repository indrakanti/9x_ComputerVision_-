"""Compare live-compatible Python/native IPC on generated frames; no aircraft."""
import sys
from dataclasses import fields, replace
from pathlib import Path
from tempfile import TemporaryDirectory

from dronevision.capstone_live import NativeEngine
from dronevision.leader import Profile
from dronevision.leader_replay import scene
from dronevision.leader_vision import LeaderEngine
from dronevision.markers import save_camera, synthetic_camera
from dronevision.safety import Status

with TemporaryDirectory() as tmp:
    calibration = str(Path(tmp) / "camera.yml")
    save_camera(calibration, synthetic_camera())
    for mode in (0, 1):
        p = replace(Profile(), target_kind=mode)
        profile = Path(tmp) / "profile.txt"
        profile.write_text("".join(f"{f.name} {getattr(p, f.name)}\n" for f in fields(p)),
                           encoding="utf-8")
        py = LeaderEngine(p)
        cpp = NativeEngine(sys.argv[1], str(profile), calibration)
        try:
            for i, side in enumerate(("center", "center", "center", "center", "left",
                                      "right", "lost", "center", "center",
                                      "finish", "finish", "finish", "lost")):
                t = i/10
                flight = "GROUND" if i in (0, 12) else "AIRBORNE"
                s = Status(80, t, t, flight, i, t, True, True, True, flight_observed_at=t)
                image = scene(p, side)
                a, b = py.step(t, s, i == 0, image), cpp.step(t, s, i == 0, image)
                if a != b:
                    raise SystemExit(f"Worker mismatch {mode}:{i}: {a} != {b}")
            assert a[0] == "LANDED", a
        finally:
            cpp.close()
print("Matched 26 leader worker ticks")
