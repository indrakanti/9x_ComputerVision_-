# Hands-off execution and physical qualification

This is an experimental implementation, not an aircraft flight clearance.
The official V2 rules restrict touching the computer after takeoff except for
emergency intervention; confirm the current event's actual protocols and
equipment eligibility with judges. The provided visual finish-marker protocol is
a practice example and is not proof of course completion.

- [DroneQuest V2 rules](https://www.robofest.net/images/2627/DroneQuest2027_V2.pdf)
- [Tello SDK 2.0](https://dl-cdn.ryzerobotics.com/downloads/Tello/Tello%20SDK%202.0%20User%20Guide.pdf)

## Two separate operating paths

1. **Supervised practice**, in LIVE.md, uses keyboard heartbeat plus independent
   human airborne/ground observations and is not a competition run.
2. **Hands-off candidate**, in competition_live.py, consumes a single explicit
   preflight permit. After judge-start (t), ordinary keys do nothing. ESC is an
   emergency request routed through the landing supervisor. It is not a
   guaranteed stop, and an intervention invalidates a practice competition run.
   The permit is not an asserted periodic heartbeat: a human must continuously
   supervise outside the host and intervene if needed. If the actual field does
   not support an approved independently recoverable emergency procedure, do
   not arm. Static course/landing approval cannot prove ongoing clearance.

Python handles shared transport, independent-of-ACK flight-state observer and
session orchestration. The engine is selectable: Python perception/controller
or the C++ OpenCV leader worker. The hardware host is gated on a matching
profile, calibration, source fingerprint (and native executable if selected),
aircraft serial and reviewed physical evidence. No qualification manifest is
shipped. The code cannot certify the provenance of a human-provided manifest:
the instructor/team must inspect genuine independent recordings and obtain
organizer approval. Never fabricate evidence or edit the gate to launch.

## Observer contract

SDK state supplies height, time-of-flight distance, velocities and motor time,
not an authoritative on-ground flag. Candidate labels require agreement across
these signals and new timestamped packets over windows. Height alone, command
ACK, a single sample, repeated cached timestamp, invalid fields, stale state,
sensor disagreement and insufficient observation time cannot establish a new
flight transition. The observer is separate from the command response path.
Conservative classroom thresholds in flight_observer.py are **not validated
Tello characteristics**. Some firmware, floors, lighting or payloads may
invalidate the assumptions and prevent flight or confirmation. UDP has no
sender acquisition timestamp in this interface: receipt age does not prove
data freshness at the sensor. Measure actual latency, sequence behavior and
false positives under independent observation. Do not fly based on a guessed
airborne or ground indication. Even a qualified software indication needs
visual verification after the run.

## Capture and review evidence

Under an instructor-approved supervised practice plan, use the existing host
with a unique qualification-log path; no new hands-off flight is required to
collect evidence. Practice with guards, an empty bounded course, a known clear
landing area and a documented recovery procedure. First test all behavior
grounded (propulsion-disabled test fixture where appropriate). The log captures
received raw SDK state and the actual send-time of takeoff/land requests.
It also records command-specific transport faults and rejected telemetry polls,
which disqualify the trial.
It does not label ground truth and includes two seconds of grounded telemetry
after the operator-observed landing. Use an independently synchronized video
or other validated flight-state reference, not the SDK or its ACK, to annotate
each packet in a COPY of the log with truth GROUND, AIRBORNE or UNKNOWN.
Keep original logs and independent recordings; strictly increasing monotonic
times must be preserved. Example record shapes below are illustrational only:

```json
{"at":0.1,"packet":"<recorded SDK state>","truth":"GROUND"}
{"at":2.14,"command":"takeoff"}
```

Review trace against the same observer. The qualification evaluator rejects
false-positive labels, missed transitions, stale pre-command evidence,
confirmation at or after the five-second command deadline, and confirmation
latency above two seconds from the first independent truth observation of the
transition (UNKNOWN annotations do not restart the clock).
After launch it rejects packet gaps above 0.3 seconds, loss of confirmed airborne
or ground evidence, and recorded transport/telemetry failures. It also rejects duplicate
trace hashes or video references, mutated evidence, unsafe/intervened trials,
nonphysical manifests, and fewer than 90% complete among at least twenty
independent trials.
These are **project gates**, not official competition scoring. If they cannot
be met, do not enable hands-off flight. Actual sensor/decoder latency, video
freshness, range, obstacle clearance, containment, and safe landing need
additional independently observed evidence. No collisions are acceptable.
One-shot commands and deadlines are tested in CI; a Wi-Fi link can still fail.

## Manifest

Generate configuration fingerprints without hardware:

```bash
python -m dronevision.qualification --profile configs/leader_practice.txt --calibration actual-camera.yml
```

Add --native-worker build-camera/leader_worker for the native variant.
The instructor must assemble a manifest containing:

- kind: physical; reviewed_by, site, aircraft_serial, protocol_review:
  nonempty named reviewer, location, actual firmware-reported serial and
  reference to documented organizer protocol and safety review.
- profile_sha256, calibration_sha256, software_sha256, engine: exact output
  of the fingerprint utility. A code/config/worker change invalidates review.
- trials: at least twenty distinct reviewed trace records, each with trace
  (path relative to manifest), sha256 (SHA-256 of the annotated file),
  video_reference (unique independent recording or a distinct timestamped segment
  reference within a longer recording), safe=true only if
  the observer verifies no unsafe events, intervention=false only if no
  unplanned intervention, and complete=true/false based on actual task.
  Normal supervised practice confirmation keys are not unplanned interventions;
  the recorded trial still does not prove a hands-off flight has occurred.

No template records with invented physical data are provided. Check evidence
using the same options plus --manifest path/to/review.json. Screenshots alone
are insufficient. A successful check is not a certificate or proof of
physical origin; the named reviewer retains responsibility.

## Experimental run (disabled until real reviewed evidence exists)

Only after all gates and independent review, on judge go press t once.
A rejected preflight ends the session; no retry/rearm in the same process.
Use the actual event-approved target/start/end signal configuration.

```bash
python -m dronevision.competition_live --profile configs/leader_practice.txt --calibration actual-camera.yml --manifest path/to/review.json --live --confirm-supervised-clear-course --confirm-judge-protocol
```

For the C++ engine append the matching --native-worker path. The CLI checks
manifest and fingerprints before opening sockets, then checks the actual SDK
serial before streaming or issuing flight commands. No software-only test or
generated replay can populate the manifest. The host does not count passed
barriers or confirm official scores. Verify actual final result with judges.

