# DroneQuest capstone acceptance plan
Target: one integrated, configurable application per language, executing on a laptop
connected to Tello over Wi-Fi, not custom firmware on the aircraft.
Official rules: https://www.robofest.net/index.php/current-competitions/dronequest
Confirm current rules and permitted preparation with organizers before release.
The project must teach students to understand, modify and test their own entry.

## Architecture
Camera source -> detector -> target tracker -> mission state machine ->
bounded flight controller -> safety gate -> drone transport.
Safety gate also consumes battery, link health and frame freshness.
Inputs: synthetic frames, recorded video and live camera. Outputs: logs, mock commands,
and explicitly enabled real hardware commands.

## Implemented mission-planning boundary
Labs 27–30 provide an independent state machine and typed evidence adapter
from color/marker/flow cues. The practice route is a configurable sequence,
not the official competition course. Intent labels are not flight commands.
The safety supervisor now converts mission intent to bounded RC or landing intent. The opt-in live host now maps supervised intents to one-shot UDP commands and bounded RC, with either Python or C++ perception and control. The offline default records commands without transmitting them. Physical validation remains outstanding.

## Supervisor contract (labs 31–34)
- Call update on a fixed-rate monotonic scheduler, even if the video stops.
- TAKEOFF / LAND are one-shot intents; WAIT emits no command. HOLD emits zero RC only in the active state; RC emits bounded motion. OPERATOR_REQUIRED is an alert, not an aircraft command.
- Use actual independently observed flight state and timestamp, not command ACKs or cached height alone. Do not fabricate operator/clearance/landing approval, fresh link, or frame timestamps.
- Ground/airborne evidence has its own timestamp and must be fresh (default maximum age one second), finite, non-future and strictly after the applicable transition intent for post-command confirmation. A synchronous offline status may omit this timestamp only when its label was observed at telemetry time; live adapters must supply it explicitly.
- The takeoff/landing transition deadline is exclusive (default five seconds). A late observation cannot convert a timed-out landing into LANDED. Cached, stale or invalid flight evidence cannot authorize active movement. If evidence becomes uncertain during active flight, the supervisor requests landing subject to the existing link/area rules.
- Transport errors latch per command in the shared host. A failed or missing ACK is not evidence of touchdown. A fault inhibits flight motion; when a landing has already been requested, alert the operator and continue independent ground observation until the original deadline. Do not retry or rearm. A faulted run cannot count as a successful host run even if ground is observed.
- If the link or approved landing area is unavailable, do not claim that landing or hover succeeded. The operator must follow an agreed recovery procedure.
- Default battery, timing and RC limits are educational starting values, not validated Tello limits. No sensor or watchdog here proves obstacle clearance. Hardware commissioning must validate transport scheduling, telemetry and observation semantics. See [LIVE.md](LIVE.md).

## Release gates (planned, not measured)
- Offline replay: target acquisition, occlusion, false positives, target loss, start/end.
- Fault injection: stale video, low battery, missing acknowledgement, cleanup.
- Supervised flight: tune bounded speed, distance and yaw on a clear course.
- Barrier practice: assess clearance and target following using competition-like layout.
  Monocular target following alone does not establish obstacle clearance.
- Score/time/completion and failure log over at least 20 representative practice runs.
  Proposed target: 18/20 clean completions before competition use; no collisions accepted.
- Offline configuration and dependencies; no online assistance needed during a run.
- Student can explain and independently adjust permitted settings.

Winning cannot be guaranteed. Hardware and rule compliance must be demonstrated.


## 2027 Follow-the-Leader release gate
[COMPETITION.md](COMPETITION.md) maps the published V2 rules to the new leader
controller and identifies remaining evidence. The old fixed-waypoint route is
not the competition task. The keyboard-based host in LIVE.md is supervised
practice only, not a rules-compliant competition run. Never treat the scripted
benchmark as a judged score or physical validation.

The separate hands-off candidate is implemented in competition_live.py, sharing
the same Python/native worker contract. See HANDS_OFF.md. Offline tests do not
qualify the sensor observer or the aircraft; physical evidence remains required.

