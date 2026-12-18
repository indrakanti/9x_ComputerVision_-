"""Opt-in supervised hardware host for Python or native C++ capstone engines."""
import argparse
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from threading import Lock, Thread
from time import monotonic, sleep

import cv2
import numpy as np

from dronevision.capstone import Controller, command_for
from dronevision.leader import load_profile
from dronevision.leader_vision import LeaderEngine
from dronevision.markers import load_camera
from dronevision.mission import load_route
from dronevision.mission_vision import sample_from_frames
from dronevision.safety import Limits, Status, dispatch_inputs_fresh
from dronevision.tello_io import TelloIO, report_command_faults


class Decoder:
    def __init__(self):
        self.lock = Lock()
        self.latest = (-1, -1.0, None)
        self.stopped = False
        self.thread = Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        capture = cv2.VideoCapture()
        try:
            if not capture.open("udp://0.0.0.0:11111", cv2.CAP_FFMPEG,
                                [cv2.CAP_PROP_OPEN_TIMEOUT_MSEC, 5000,
                                 cv2.CAP_PROP_READ_TIMEOUT_MSEC, 1000]):
                return
            seq = 0
            while not self.stopped:
                ok, image = capture.read()
                if not ok:
                    return
                seq += 1
                with self.lock:
                    # Decode/receipt time, NOT camera exposure time.
                    self.latest = (seq, monotonic(), image)
        finally:
            capture.release()

    def read(self):
        with self.lock:
            return self.latest

    def close(self):
        self.stopped = True
        self.thread.join(timeout=2)


class PythonEngine:
    def __init__(self, route, camera):
        self.controller = Controller(route)
        self.camera = camera
        self.previous = None
        self.previous_at = -1.0
        self.last = -1

    def step(self, now, s, start, image):
        sample = None
        if (image is not None and s.frame_sequence > self.last
                and self.previous_at < s.frame_at <= now <= s.frame_at+.25):
            expected = self.controller.expected
            if expected and self.previous is not None and s.frame_at-self.previous_at <= .25:
                sample = sample_from_frames(self.previous, image, expected, self.camera,
                                            s.frame_sequence, s.frame_at)
            self.previous, self.previous_at, self.last = image, s.frame_at, s.frame_sequence
        t = self.controller.tick(now, s, sample, start)
        return (t.safety.state, t.safety.action, t.safety.reason,
                t.mission.state, str(t.mission.waypoint), command_for(t.safety))

    def close(self):
        pass


class NativeEngine:
    """Binary frame IPC; C++ owns perception, mission and safety, Python owns I/O."""

    def __init__(self, executable, route, calibration):
        self.process = subprocess.Popen([executable, route, calibration],
                                        stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.last = -1

    def step(self, now, s, start, image):
        if image is not None and s.frame_sequence > self.last:
            rows, cols = image.shape[:2]
            pixels = image.tobytes()
            self.last = s.frame_sequence
        else:
            rows = cols = 0
            pixels = b""
        header = (now, s.battery, s.telemetry_at, s.link_at, s.flight, s.frame_sequence,
                  s.frame_at, int(s.operator_ok), int(s.clearance_ok), int(s.landing_ok),
                  int(s.abort), int(s.transport_fault), s.flight_observed_at, int(start),
                  rows, cols)
        self.process.stdin.write((" ".join(map(str, header))+"\n").encode("ascii"))
        self.process.stdin.write(pixels)
        self.process.stdin.flush()
        line = self.process.stdout.readline(512).decode("ascii").strip()
        parts = line.split(",")
        if len(parts) != 6:
            raise RuntimeError("Native engine stopped or invalid response")
        return tuple(parts)

    def close(self):
        self.process.kill()
        self.process.wait(timeout=2)
        self.process.stdin.close()
        self.process.stdout.close()


def run(args):
    camera = load_camera(args.calibration)
    route = load_route(args.route) if args.route else None
    profile = load_profile(args.leader_profile) if args.leader_profile else None
    if camera.width > 3840 or camera.height > 2160:
        raise ValueError("Calibration resolution exceeds frame limit")
    engine = (NativeEngine(args.native_worker, args.leader_profile or args.route, args.calibration)
              if args.native_worker else LeaderEngine(profile) if profile
              else PythonEngine(route, camera))
    executor = ThreadPoolExecutor(max_workers=1)
    io = None
    decoder = None
    area = False
    flight, observed, heartbeat = "UNKNOWN", -1.0, -1.0
    grounded = False
    error = None
    abort = False
    log = None
    recorded = -1.0
    reported_faults = set()
    limits = Limits()
    try:
        io = TelloIO()
        io.setup("command")
        if args.qualification_log:
            log = open(args.qualification_log, "x", encoding="utf-8")
            print("Aircraft serial for evidence:", io.serial())
        io.setup("streamon")
        decoder = Decoder()
        print("c approve clear flight/landing area; x revoke; SPACE supervision heartbeat")
        print("g confirm visually grounded; a confirm visually airborne; t arm; l/q land")
        print("Refresh a within one second while airborne; stale observation requests land.")
        while True:
            seq, stamp, image = decoder.read()
            if image is not None:
                cv2.imshow("Tello supervised capstone", image)
            else:
                # GUI exists before live video without inventing a valid frame.
                cv2.imshow("Tello supervised capstone", np.zeros((160, 320, 3), np.uint8))
            key = cv2.waitKey(100) & 0xff
            now = monotonic()
            if key in (ord("g"), ord("a")):
                flight = "GROUND" if key == ord("g") else "AIRBORNE"
                observed = now
            if key == ord("c"):
                area = True
            if key == ord("x"):
                area = False
            if key == ord(" "):
                heartbeat = now
            if key in (ord("l"), ord("q"), 27):
                if not io.takeoff_sent and flight != "AIRBORNE":
                    break
                abort = True
            start = key == ord("t")
            io.poll()
            if log is not None and io.state_packet is not None and io.state_at > recorded:
                recorded = io.state_at
                log.write(json.dumps({"at": recorded, "packet": io.state_packet.decode("ascii")})
                          +"\n")
            if log is not None and io.state_rejected:
                log.write(json.dumps({"at": monotonic(), "telemetry_rejected": True})+"\n")
            report_command_faults(io, reported_faults, log)
            now = monotonic()
            if image is not None and image.shape != (camera.height, camera.width, 3):
                seq, stamp, image = -1, -1.0, None
            battery = io.battery if io.state_packet is not None else -1
            status = Status(battery, io.state_at, io.state_at, flight, seq, stamp,
                            now-heartbeat <= 2, area, area, abort, io.fault, observed)
            f = executor.submit(engine.step, now, status, start, image)
            state, action, reason, mission, waypoint, command = f.result(timeout=.20)
            print(state, action, reason, mission, waypoint, flush=True)
            # Recheck independent timestamps after processing, immediately before send.
            dispatch_now = monotonic()
            fresh = (dispatch_inputs_fresh(dispatch_now, status, limits)
                     and 0 <= dispatch_now-heartbeat <= 2)
            if command.startswith("rc ") and not fresh:
                command = "rc 0 0 0 0"
            if command == "takeoff" and not fresh:
                raise RuntimeError("Preflight became stale before dispatch")
            io.emit(command)
            if log is not None and command in ("takeoff", "land"):
                log.write(json.dumps({"at": monotonic(), "command": command})+"\n")
            if state == "LANDED":
                grounded = True
                if log is not None:
                    # Evidence after observed touchdown; no motion commands.
                    until = monotonic()+2
                    while monotonic() < until:
                        io.poll()
                        if io.state_packet is not None and io.state_at > recorded:
                            recorded = io.state_at
                            log.write(json.dumps({
                                "at": recorded, "packet": io.state_packet.decode("ascii")
                            })+"\n")
                        if io.state_rejected:
                            log.write(json.dumps({"at": monotonic(), "telemetry_rejected": True})
                                      +"\n")
                        report_command_faults(io, reported_faults, log)
                        sleep(.08)
                break
            if state == "FAULT" or action == "OPERATOR_REQUIRED":
                print("OPERATOR REQUIRED: check aircraft; no safe state is assumed.", flush=True)
                if state == "FAULT":
                    break
    except (Exception, KeyboardInterrupt) as exc:
        error = exc
        print(f"Session interrupted: {exc!r}. Operator must check aircraft.")
    finally:
        # Best effort only on unexpected host failure, and never retry LAND.
        # A receive-side state packet is not proof of command delivery.
        if io is not None:
            if (error is not None and io.takeoff_sent and not io.land_sent
                    and area and monotonic()-io.state_at <= 1):
                try:
                    io.emit("land")
                    print("One best-effort landing request sent; verify touchdown independently.")
                except (OSError, RuntimeError) as exc:
                    print(f"Landing request failed: {exc}")
            if grounded or (not io.takeoff_sent and flight != "AIRBORNE" and not io.land_sent):
                try:
                    io.setup("streamoff")
                except (OSError, RuntimeError) as exc:
                    print(f"Stream cleanup failed: {exc}")
            else:
                print("Ground NOT confirmed. Operator must recover the aircraft.")
            io.close()
            try:
                report_command_faults(io, reported_faults, log)
            except OSError as exc:
                error = exc
                print(f"Could not record transport failure: {exc}")
        if log is not None:
            log.close()
        if decoder is not None:
            decoder.close()
        engine.close()
        executor.shutdown(wait=False, cancel_futures=True)
        cv2.destroyAllWindows()
    return 0 if (error is None and (io is None or not io.fault)
                 and (grounded or io is None or not io.takeoff_sent)) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--route")
    modes.add_argument("--leader-profile", help="Supervised practice only; not competition mode")
    parser.add_argument("--calibration", required=True)
    parser.add_argument("--native-worker")
    parser.add_argument("--qualification-log", help="Exclusive raw JSONL file, no truth labels")
    parser.add_argument("--operator-confirm", action="store_true")
    args = parser.parse_args()
    if not args.live or not args.operator_confirm:
        parser.error("Real flight requires --live and --operator-confirm; "
                     "use capstone_replay offline")
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()

