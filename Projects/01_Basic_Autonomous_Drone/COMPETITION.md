# DroneQuest 2027 readiness guide

Official references (checked December 17, 2026):
- [DroneQuest event page](https://www.robofest.net/index.php/current-competitions/dronequest)
- [2027 V2 rules, November 4, 2026](https://www.robofest.net/images/2627/DroneQuest2027_V2.pdf)
- [Judging scorecard](https://www.robofest.net/images/2627/DroneQ2027scorecard.pdf)

The actual task is to follow the designated object carried by the human leader,
not to visit a predetermined sequence of marker IDs. The leader chooses a path
using the STEM question; the drone tracks the object. Judges reveal the target,
field, and start/end behavior. Build for either three or four barrier groups and
a 120-second run. Students must independently configure and explain their code;
the timed preparation period excludes outside help and internet/AI tools.

## What this repository implements

| Requirement | Implementation and evidence |
|---|---|
| Unknown target | Strict integer profile; HSV including wrap-around or 4x4 ArUco ID. Calibrate the object offline; other object classes need a new detector. |
| Continuous leader tracking | Two observations before movement; PID yaw, centered forward approach, area-band hold. No fixed left/right route; no STEM answer prediction. |
| Temporary loss | Stop motion, reacquire on two new valid frames; persistent loss requests landing through supervisor. |
| End behavior | Separate centered marker seen in three fresh frames requests landing as a **practice** example. Must be replaced/configured to the revealed protocol; marker visibility is not proof of crossing the end line. |
| Timing | Practice mission deadline 115 s by default reserves five seconds for the landing transition; this is not a measured landing time guarantee. |
| Two rounds | Practice scoring consumes human-observed results, not inferred banner crossings. Reset drops previously earned points in the trial record; see official scorecard. |
| No normal host interaction after takeoff | A separate experimental hands-off host is implemented with a qualified-sensor gate. Actual physical evidence, announced protocol and organizer approval remain outstanding. The practice host still requires heartbeat and visual confirmations; do not disable these. See HANDS_OFF.md. |
| Real flight safety and rules | **Outstanding**. Monocular vision cannot prove clearance, course containment, passing an entire banner or touchdown. Test under qualified supervision and obtain organizer approval before entering. |

The controller may stop/land rather than complete an unsafe or uncertain run.
It cannot guarantee a win. No real-aircraft measurements are included.

## 30-minute preparation rehearsal (offline, students only)

1. Before the timed period: install dependencies, build and test both variants,
   prepare calibration, printed notes, charged batteries, guards and team ID.
2. First 5 minutes: read judge-announced object and start/end instructions;
   confirm whether the supplied detector can identify it.
3. Minutes 5–15: tune color/marker profile from observed images, including
   distractors and varied lighting; verify start/finish interpretation.
4. Minutes 15–25: replay representative left/right leader paths and temporary
   target loss; verify conservative stopping behavior. Only practice on a clear
   supervised field when approved.
5. Last 5 minutes: record exact config and program hash; check battery, pack
   and follow event impound instructions. No outside assistance during work time.

## Profile units and tuning

`configs/leader_practice.txt` is a deliberately non-official example. All keys
must occur once. Hue values are OpenCV 0–179, S/V 0–255; hue min greater than max
wraps across red. Area values are per thousand of the image; they are **not**
meters. Deadband is thousandths of normalized horizontal error. PID operates on
that error and produces bounded yaw RC, not angular degrees. Forward is bounded
SDK RC, not distance. If the object is too large or vertically far from center,
the controller holds; it does not back up or climb. Use small gains, evaluate
oscillation and stop before real flight. The expansion cue is advisory only.

## Verification and metrics

- `python -m dronevision.leader_replay` exercises real OpenCV on generated
  color and marker images, with finish and prolonged loss cases.
- `python -m dronevision.leader_benchmark` evaluates twenty seeded 3/4-group
  scripted observation sequences (including four loss cases). Counts signed yaw
  decisions, one-shot takeoff/land and expected terminal state. Script time is
  not flight time; no trajectories, collisions, or scores are simulated.
- Native CI runs CTest and compares actual Python/native worker frames and
  command responses. The aircraft is never connected in CI.

For a real supervised practice run, record exact profile, code hash, camera
resolution, battery before/after, latency distribution, number of target losses,
wrong-direction commands, manual interventions, collisions, perimeter departures,
observed barrier passages and time. Use the score calculator separately:
```python
from dronevision.competition_score import Round, two_rounds
r1 = Round(True, ("correct", "correct", "wrong"), True)
r2 = Round(True, ("correct", "correct", "correct"), True, time_left=12)
print(two_rounds(r1, r2))
```
These are examples, not measured runs. When a reset occurs, enter only results
from the restarted attempt and set reset=True. Only a perfect run has a recorded
time-left tie breaker. Use the official scorecard for all judged decisions.

## Before attempting a competition run

- [ ] Student independently explains and edits the controller.
- [ ] Confirm current rules and announced start/end requirements; verify team and
  hardware eligibility with organizers.
- [ ] Actual camera calibration and visual target identification under varied
  conditions; no synthetic calibration used for flight.
- [ ] Grounded video/UDP test; measure end-to-end latency and stale buffering.
- [ ] Validate independent flight-state observation; command ACKs and cached
  heights alone do not establish takeoff/touchdown.
- [ ] Confirm hands-off event integration and independent approved emergency stop.
- [ ] Validate a bounded, clear test course with guards and instructor supervision.
- [ ] Train leader at slow stable pace; demonstrate correct side passages,
  safe separation, containment and verified finish using observers.
- [ ] Measure at least 20 representative supervised runs; proposed gate 18/20
  complete without unsafe events and zero collisions. Stop after any unsafe event
  and investigate. This is a project target, not official scoring.
- [ ] Final code and config freeze; offline preparation, no assistance during run.
