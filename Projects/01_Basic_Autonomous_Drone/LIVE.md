# Supervised Tello commissioning (experimental)

**Offline replay is the supported default.** This is student research software,
not a flight-certified system or a competition-validated entry. No real flight,
latency, obstacle clearance or emergency recovery has been validated. Arrange an
adult supervisor, propeller guards, empty bounded indoor test space, and an agreed
independent recovery procedure before enabling real commands. Do not fly near people.
The operator must maintain direct visual contact; do not use this on a course with
unknown clearance. If a reliable independent recovery procedure is unavailable,
do not arm. Start with grounded camera/telemetry checks and propulsion-disabled
test fixtures under instructor guidance.

## Architecture

Camera decode -> OpenCV color/ArUco/flow -> ordered mission -> safety supervisor
-> command serializer -> shared UDP host. The native worker receives binary BGR
frames and metadata over a local pipe; it runs the actual C++ perception, mission
and supervisor, not Python CV. The Python host owns hardware exchange and GUI in
both modes. The test replay does not simulate physical flight.

Use the SDK 2.0 documentation:
https://dl-cdn.ryzerobotics.com/downloads/Tello/Tello%20SDK%202.0%20User%20Guide.pdf

Command endpoint 192.168.10.1:8889; state 8890; video 11111. Separate UDP command
sockets prevent ordinary late-reply reuse. RC is sent without waiting for an ACK.
State reception is evidence of inbound connectivity only, not guaranteed control
delivery. A positive command acknowledgement does not confirm takeoff or landing.
The operator explicitly observes and timestamps those transitions independently.
Video timestamps are local decoder receipt times, not true camera exposure times.
A buffered stream can still be late; measure and validate latency before flight.

## Prepare

1. Finish labs 01–34 and run `python -m dronevision.capstone_replay`.
2. Install `python -m pip install -e ".[vision,dev]"` and connect laptop Wi-Fi
   to Tello. Close other SDK clients and verify firewall access.
3. Calibrate the **actual** Tello camera and resolution using Lab 19. Do not use the
   synthetic calibration. The current marker model assumes a measured 0.12 m
   marker side (not the paper dimensions). The provided practice route is not an
   official DroneQuest course. It uses marker 7, centered yellow, marker 8.
4. First run the grounded host. Do not press t. Verify video shape, current
   telemetry and operator controls. Close with q. Configure the actual course and
   test in stages with an instructor before enabling flight.

## Explicit opt-in

Python engine:

```bash
python -m dronevision.capstone_live --live --operator-confirm --route configs/practice_route.txt --calibration path/to/actual-camera.yml
```

Native engine using exactly the same shared host (Windows use Release path):

```bash
python -m dronevision.capstone_live --live --operator-confirm --route configs/practice_route.txt --calibration path/to/actual-camera.yml --native-worker build-camera/capstone_worker
```

The flags enable the host only; no automatic takeoff. The operator must see a
clear area and approve it with c, keep supervision current with SPACE (at least
every two seconds), visually confirm grounded with g, and press t within one
second of g. If preflight fails, no launch. Press a only upon actual observed
airborne state and refresh that independent observation within one second for
as long as the aircraft is actually airborne. If an observation expires, the
supervisor requests landing; refreshing battery telemetry or SPACE does not
refresh flight evidence. Never hold/repeat a key without observing the aircraft.
If these practice inputs cannot be maintained safely, do not arm. Press l or q
to request landing; press g only after observed
touchdown. Press x to revoke area clearance, which requires operator recovery
rather than pretending a landing is safe. Escape requests landing after launch.
Do not exit on the assumption a command was delivered.

Both takeoff and landing are one-shot intents; neither is retried automatically.
Command-specific errors (send, rejected/missing/late ACK or unresolved response
at cleanup) are reported and persist for the session. A response error while
landing does not stop bounded observation of independently confirmed ground.
The operator must respond to alerts; the host never assumes a safe state from
an ACK, and a faulted session exits unsuccessfully even if ground is observed.
The host does best-effort one-shot landing on an unexpected host exception only
if takeoff was attempted, no prior landing request, inbound state fresh and the
operator-approved area remains clear. On uncertain flight state, link loss or
timeout, alerts are not proof of safe hover or landing. Follow the agreed
operator recovery procedure. The GUI/backend, OS scheduler, UDP network and
camera can all stall; this is not a hard real-time controller.

Current policy uses simple discrete bounded RC (not tuned PID); marker sizes and
course geometry still require validation. A false positive or missed barrier
remains possible; there is no general obstacle avoidance. CI covers offline
generated images, protocol loopback, native worker IPC and command parity, not
the physical aircraft. Do not use autonomous motion until the commissioning
and hardware acceptance gates are completed.


## Configurable Follow-the-Leader practice

The shared host can load a leader profile instead of the earlier waypoint route.
This uses PID yaw and area-based forward control; no blind search or backward
motion is commanded. The profile holds a separate test finish-marker ID.
It is not an announced start/end procedure.

```bash
python -m dronevision.capstone_live --live --operator-confirm --leader-profile configs/leader_practice.txt --calibration path/to/actual-camera.yml
```

For native CV/control, build the camera configuration and add
`--native-worker build-camera/leader_worker` (Windows: Release directory).
The existing operator heartbeat, airborne and ground confirmation controls still
apply. This is explicitly **not a competition run mode**, because the 2027 rules
restrict touching the host once flight begins. Do not bypass supervision checks
or manufacture telemetry timestamps to simulate compliance. See COMPETITION.md.

For instructor-supervised physical evidence capture, optionally add
`--qualification-log unique-raw-trial.jsonl`. It records raw SDK telemetry and
actual transition-send times; it does not provide independent ground truth.
See [HANDS_OFF.md](HANDS_OFF.md) for annotation and review. The separate
experimental hands-off host never uses practice heartbeat keys.

