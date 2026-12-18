"""Actual Python and C++ image engines under the same hands-off orchestration."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from dronevision.capstone_live import NativeEngine
from dronevision.hands_off import HandsOffSession, Permit
from dronevision.leader import load_profile
from dronevision.leader_replay import scene
from dronevision.leader_vision import LeaderEngine
from dronevision.markers import save_camera, synthetic_camera


def run(engine, profile, emergency, fault_at=None):
    session = HandsOffSession(engine, Permit(True, True, True))
    result = []
    for i in range(65):
        t = i/10
        air = 16 <= i < 29
        h, tof = (65, 65) if air else (0, 8)
        packet = f"bat:80;h:{h};tof:{tof};vgx:0;vgy:0;vgz:0;time:{int(i >= 16)};".encode()
        image = scene(profile, "finish" if 25 <= i <= 28 else "center")
        row = session.tick(t, t, packet, i, t, image, start=i == 15,
                           stop=emergency and i == 25,
                           transport_fault=fault_at is not None and i >= fault_at)
        result.append(row)
        if row[-1] in ("takeoff", "land"):
            session.sent(row[-1], t+.001)
        if row[0] in ("LANDED", "FAULT"):
            break
    assert result[-1][0] == "LANDED", result
    assert sum(r[-1] == "takeoff" for r in result) == 1
    assert sum(r[-1] == "land" for r in result) == 1
    if fault_at is not None:
        assert not any(r[-1].startswith("rc") for r in result[fault_at:])
        assert any(r[1] == "OPERATOR_REQUIRED" for r in result[fault_at:])
    return result


profile_path = "configs/leader_practice.txt"
profile = load_profile(profile_path)
with TemporaryDirectory() as tmp:
    path = str(Path(tmp)/"camera.yml")
    save_camera(path, synthetic_camera())
    for emergency, fault_at in ((False, None), (True, None), (False, 17), (False, 29)):
        py = LeaderEngine(profile)
        cpp = NativeEngine(sys.argv[1], profile_path, path)
        try:
            a, b = run(py, profile, emergency, fault_at), run(cpp, profile, emergency, fault_at)
            if a != b:
                raise SystemExit(f"Hands-off parity failure: {a} != {b}")
            print(f"Matched {len(a)} hands-off ticks; emergency={emergency}; fault_at={fault_at}")
        finally:
            cpp.close()

