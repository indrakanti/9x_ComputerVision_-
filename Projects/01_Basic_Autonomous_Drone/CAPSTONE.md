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
No automatic motion or landing is connected to this state machine yet.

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
