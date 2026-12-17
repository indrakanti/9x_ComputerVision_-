"""Configurable HSV/ArUco leader and practice end-signal detection."""
import cv2

from dronevision.frame_health import FrameGate
from dronevision.leader import LeaderController, LeaderSample
from dronevision.markers import detect_markers
from dronevision.motion import estimate_motion


def observe(image, p, sequence, capture, previous=None):
    h, w = image.shape[:2]
    markers = detect_markers(image)
    ends = [m for m in markers if m.id == p.finish_id]
    finish = False
    if len(ends) == 1:
        corners = ends[0].corners
        center = corners.mean(axis=0)
        finish = (cv2.contourArea(corners) >= .01*w*h
                  and abs(2*float(center[0])/w-1) <= .3
                  and abs(2*float(center[1])/h-1) <= .3)
    hazard = False
    if previous is not None:
        motion = estimate_motion(previous, image)
        hazard = motion.confident and motion.scale >= 1.06
    if p.target_kind == 1:
        targets = [m.corners for m in markers if m.id == p.marker_id]
    else:
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        if p.h_min <= p.h_max:
            mask = cv2.inRange(hsv, (p.h_min, p.sat_min, p.val_min), (p.h_max, 255, 255))
        else:
            mask = cv2.inRange(hsv, (p.h_min, p.sat_min, p.val_min), (179, 255, 255))
            mask |= cv2.inRange(hsv, (0, p.sat_min, p.val_min), (p.h_max, 255, 255))
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        targets = [c for c in contours if cv2.contourArea(c) >= p.min_area*w*h/1000]
    targets.sort(key=cv2.contourArea, reverse=True)
    valid = bool(targets) and (len(targets) == 1 or (
        p.target_kind == 0 and cv2.contourArea(targets[1]) < .5*cv2.contourArea(targets[0])))
    if valid:
        contour = targets[0]
        x, y, bw, bh = cv2.boundingRect(contour)
        area = cv2.contourArea(contour)/(w*h)
        m = cv2.moments(contour)
        if x > 0 and y > 0 and x+bw < w and y+bh < h and m["m00"] and area >= p.min_area/1000:
            return LeaderSample(sequence, capture, 2*m["m10"]/m["m00"]/w-1,
                                2*m["m01"]/m["m00"]/h-1, area, True, finish, hazard)
    return LeaderSample(sequence, capture, finish=finish, hazard=hazard)


class LeaderEngine:
    """Same worker contract as the fixed-waypoint teaching engine."""
    def __init__(self, profile):
        self.profile = profile
        self.controller = LeaderController(profile)
        self.gate = FrameGate()
        self.previous = None
        self.previous_at = -1.0

    def step(self, now, s, start, image):
        from dronevision.capstone import command_for

        sample = None
        if image is not None and self.gate.accept(s.frame_sequence, s.frame_at, now):
            previous = self.previous if s.frame_at-self.previous_at <= .25 else None
            sample = observe(image, self.profile, s.frame_sequence, s.frame_at, previous)
            self.previous, self.previous_at = image, s.frame_at
        t = self.controller.tick(now, s, sample, start)
        return (t.safety.state, t.safety.action, t.safety.reason,
                t.mission.state, str(t.mission.waypoint), command_for(t.safety))

    def close(self):
        pass
