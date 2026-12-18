"""Experimental hands-off Tello host, gated on physical evidence and human review."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from time import monotonic

import cv2
import numpy as np

from dronevision.capstone_live import Decoder, NativeEngine
from dronevision.hands_off import HandsOffSession, Permit
from dronevision.leader import load_profile
from dronevision.leader_vision import LeaderEngine
from dronevision.markers import load_camera
from dronevision.qualification import check_release
from dronevision.tello_io import TelloIO, report_command_faults


def run(args):
    if not (args.live and args.confirm_supervised_clear_course and args.confirm_judge_protocol):
        raise ValueError("Explicit approval required")
    # No sockets, video or motors before review and exact configuration checks.
    expected = check_release(args.manifest, args.profile, args.calibration, args.native_worker)
    camera = load_camera(args.calibration)
    if camera.width > 3840 or camera.height > 2160:
        raise ValueError("Unsupported calibration dimensions")
    profile = load_profile(args.profile)
    engine = (NativeEngine(args.native_worker, args.profile, args.calibration)
              if args.native_worker else LeaderEngine(profile))
    approved = args.confirm_supervised_clear_course
    session = HandsOffSession(engine, Permit(approved, approved, approved))
    executor = ThreadPoolExecutor(max_workers=1)
    io = decoder = None
    terminal = False
    error = False
    finish_requested = False
    reported_faults = set()
    try:
        io = TelloIO()
        io.setup("command")
        if io.serial() != expected:
            raise RuntimeError("Aircraft is not the reviewed aircraft")
        io.setup("streamon")
        decoder = Decoder()
        print("Confirm clear course and judge go before pressing t once. ESC aborts.")
        print("After t, all other keys are ignored; never assume landing succeeded.")
        while True:
            seq, stamp, image = decoder.read()
            cv2.imshow("Hands-off Tello", image if image is not None
                       else np.zeros((160, 320, 3), np.uint8))
            key = cv2.waitKey(80) & 0xff
            stop = key == 27
            if stop and not io.takeoff_sent:
                break
            start = key == ord("t") and not session.start_used
            io.poll()
            report_command_faults(io, reported_faults)
            now = monotonic()
            if image is not None and image.shape != (camera.height, camera.width, 3):
                seq, stamp, image = -1, -1., None
            future = executor.submit(session.tick, now, io.state_at, io.state_packet,
                                     seq, stamp, image, start, stop, io.fault)
            state, action, reason, mission, _, cmd = future.result(timeout=.2)
            print(state, action, reason, mission, flush=True)
            if cmd == "takeoff" and (monotonic()-stamp > .25
                                      or monotonic()-io.state_at > .35):
                raise RuntimeError("Stale preflight before send")
            if cmd.startswith("rc ") and (monotonic()-stamp > .25
                                          or monotonic()-io.state_at > .35):
                cmd = "rc 0 0 0 0"
            io.emit(cmd)
            if cmd == "land":
                finish_requested = mission == "FINISH_REQUESTED" and not session.abort
            if cmd in ("land", "takeoff"):
                session.sent(cmd, monotonic())
            if state == "DISARMED" and session.start_used:
                error = True
                print("Preflight rejected; no retry in this session.")
                break
            if state == "LANDED":
                print("Qualified sensor observer indicates ground; visually verify after run.")
                terminal = True
                break
            if action == "OPERATOR_REQUIRED":
                print("Operator recovery required; airborne state may be uncertain.")
                if state == "FAULT":
                    break
    except (Exception, KeyboardInterrupt) as exc:
        error = True
        print(f"Host interrupted: {exc!r}; follow independent recovery procedure.")
    finally:
        if io is not None:
            if (error and io.takeoff_sent and not io.land_sent
                    and monotonic()-io.state_at <= 1):
                try:
                    io.emit("land")
                    print("One best-effort landing request sent, not confirmed.")
                except (RuntimeError, OSError) as exc:
                    print(f"Landing request failed: {exc}")
            if terminal or not io.takeoff_sent:
                try:
                    io.setup("streamoff")
                except (OSError, RuntimeError):
                    error = True
            else:
                print("Ground not confirmed. Do not assume aircraft is safe.")
            io.close()
            report_command_faults(io, reported_faults)
        if decoder is not None:
            decoder.close()
        engine.close()
        executor.shutdown(wait=False, cancel_futures=True)
        cv2.destroyAllWindows()
    return 0 if (not error and (io is None or not io.fault)
                 and ((terminal and finish_requested) or io is None or not io.takeoff_sent)) else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", required=True)
    parser.add_argument("--calibration", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--native-worker")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--confirm-supervised-clear-course", action="store_true")
    parser.add_argument("--confirm-judge-protocol", action="store_true")
    args = parser.parse_args()
    if not (args.live and args.confirm_supervised_clear_course and args.confirm_judge_protocol):
        parser.error("Flight blocked: explicit human supervision, course and "
                     "protocol approval required")
    raise SystemExit(run(args))


if __name__ == "__main__":
    main()

