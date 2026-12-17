"""Offline calibrated ArUco detection and marker-guided advice."""
from dataclasses import dataclass
from math import isfinite

import cv2
import numpy as np


@dataclass(frozen=True)
class Camera:
    width: int
    height: int
    matrix: np.ndarray
    distortion: np.ndarray

    def validate(self):
        k = self.matrix
        if (self.width <= 0 or self.height <= 0 or k.shape != (3, 3)
                or not np.isfinite(k).all() or k[0, 0] <= 0 or k[1, 1] <= 0
                or not np.allclose(k[2], [0, 0, 1])
                or self.distortion.size != 5 or not np.isfinite(self.distortion).all()):
            raise ValueError("Invalid camera calibration")


@dataclass(frozen=True)
class Marker:
    id: int
    corners: np.ndarray


@dataclass(frozen=True)
class Pose:
    translation: np.ndarray
    rotation: np.ndarray
    rms_px: float


def synthetic_camera() -> Camera:
    return Camera(640, 480, np.array([[600., 0, 319.5], [0, 600., 239.5], [0, 0, 1]]),
                  np.zeros(5))


def board_points(square_m: float) -> np.ndarray:
    if not isfinite(square_m) or square_m <= 0:
        raise ValueError("Invalid board square size")
    return np.array([(x*square_m, y*square_m, 0) for y in range(6) for x in range(9)],
                    dtype=np.float32)


def calibrate_views(images: list[np.ndarray], size: tuple[int, int],
                    square_m: float) -> tuple[Camera, float]:
    """Calibrate from at least eight matched 9x6 inner-corner views."""
    obj = board_points(square_m)
    if len(images) < 8 or min(size) <= 0:
        raise ValueError("Need eight diverse views of the same resolution")
    points = [np.asarray(p, dtype=np.float32).reshape(-1, 2) for p in images]
    if any(p.shape != (54, 2) or not np.isfinite(p).all() for p in points):
        raise ValueError("Invalid chessboard corners")
    rms, k, d, _, _ = cv2.calibrateCamera([obj] * len(points), points, size, None, None)
    camera = Camera(*size, k, d)
    camera.validate()
    if not isfinite(rms):
        raise ValueError("Invalid calibration RMS")
    return camera, rms


def synthetic_calibration() -> tuple[Camera, float]:
    camera = synthetic_camera()
    obj = board_points(0.025)
    points = []
    for i in range(10):
        r = np.array([0.12*(i%3-1), 0.15*(i%4-1.5), 0.04*i])
        t = np.array([-0.10+0.01*(i%3), -0.07+0.01*(i%4), 0.55+0.04*i])
        p, _ = cv2.projectPoints(obj, r, t, camera.matrix, camera.distortion)
        points.append(p)
    return calibrate_views(points, (camera.width, camera.height), 0.025)


def calibrate_images(paths: list[str], square_m: float) -> tuple[Camera, float]:
    size = None
    points = []
    for path in paths:
        gray = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        if gray is None:
            raise ValueError(f"Cannot read {path}")
        current = (gray.shape[1], gray.shape[0])
        if size is not None and size != current:
            raise ValueError("All calibration images must have the same resolution")
        size = current
        found, corners = cv2.findChessboardCorners(gray, (9, 6))
        if found:
            corners = cv2.cornerSubPix(gray, corners, (5, 5), (-1, -1),
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT,
                                        30, 0.001))
            points.append(corners)
    if size is None:
        raise ValueError("No calibration images")
    return calibrate_views(points, size, square_m)


def save_camera(path: str, camera: Camera):
    camera.validate()
    fs = cv2.FileStorage(path, cv2.FILE_STORAGE_WRITE)
    if not fs.isOpened():
        raise ValueError("Cannot write calibration")
    try:
        fs.write("width", camera.width)
        fs.write("height", camera.height)
        fs.write("matrix", camera.matrix)
        fs.write("distortion", camera.distortion.reshape(1, 5))
    finally:
        fs.release()


def load_camera(path: str) -> Camera:
    fs = cv2.FileStorage(path, cv2.FILE_STORAGE_READ)
    if not fs.isOpened():
        raise ValueError("Cannot read calibration")
    try:
        k, d = fs.getNode("matrix").mat(), fs.getNode("distortion").mat()
        if k is None or d is None:
            raise ValueError("Missing calibration matrix")
        camera = Camera(int(fs.getNode("width").real()), int(fs.getNode("height").real()), k, d)
        camera.validate()
        return camera
    finally:
        fs.release()


def dictionary():
    return cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def generate_marker(marker_id: int, pixels: int = 120) -> np.ndarray:
    if not 0 <= marker_id < 50 or pixels < 24:
        raise ValueError("Invalid marker ID or size")
    return cv2.aruco.generateImageMarker(dictionary(), marker_id, pixels)


def detect_markers(image: np.ndarray) -> list[Marker]:
    if image.size == 0 or image.dtype != np.uint8:
        raise ValueError("Expected nonempty uint8 image")
    if image.ndim == 3 and image.shape[2] == 3:
        image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    elif image.ndim != 2:
        raise ValueError("Expected grayscale or BGR image")
    corners, ids, _ = cv2.aruco.ArucoDetector(dictionary()).detectMarkers(image)
    if ids is None:
        return []
    return [Marker(int(i), c.reshape(4, 2)) for c, i in zip(corners, ids.flatten(), strict=True)]


def marker_points(side_m: float) -> np.ndarray:
    if not isfinite(side_m) or side_m <= 0:
        raise ValueError("Invalid marker side")
    h = side_m / 2
    return np.array([[-h, -h, 0], [h, -h, 0], [h, h, 0], [-h, h, 0]],
                    dtype=np.float64)


def estimate_pose(marker: Marker, camera: Camera, side_m: float) -> Pose | None:
    camera.validate()
    obj = marker_points(side_m)
    pts = np.asarray(marker.corners, dtype=np.float64)
    if (pts.shape != (4, 2) or not np.isfinite(pts).all()
            or cv2.contourArea(pts.astype(np.float32)) < 25
            or not cv2.isContourConvex(pts.astype(np.float32))
            or np.any(pts < 1) or np.any(pts[:, 0] >= camera.width-1)
            or np.any(pts[:, 1] >= camera.height-1)):
        return None
    ok, r, t = cv2.solvePnP(obj, pts, camera.matrix, camera.distortion,
                            flags=cv2.SOLVEPNP_ITERATIVE)
    if not ok or not np.isfinite(r).all() or not np.isfinite(t).all():
        return None
    rotation, _ = cv2.Rodrigues(r)
    depth = (obj @ rotation.T + t.reshape(1, 3))[:, 2]
    if np.any(depth <= 0):
        return None
    projected, _ = cv2.projectPoints(obj, r, t, camera.matrix, camera.distortion)
    rms = float(np.sqrt(np.mean(np.sum((projected.reshape(4, 2)-pts)**2, axis=1))))
    if not isfinite(rms) or rms > 2:
        return None
    return Pose(t.flatten(), r.flatten(), rms)


def marker_advice(image: np.ndarray, camera: Camera, expected_id: int = 7,
                  side_m: float = 0.12) -> tuple[str, Pose | None]:
    camera.validate()
    if image.shape[:2] != (camera.height, camera.width):
        raise ValueError("Frame resolution differs from calibration")
    candidates = [m for m in detect_markers(image) if m.id == expected_id]
    if len(candidates) != 1:
        return "HOLD", None
    pose = estimate_pose(candidates[0], camera, side_m)
    if pose is None:
        return "HOLD", None
    x, y, z = pose.translation
    if z <= 0.35:
        return "STOP", pose
    if abs(y/z) > 0.15:
        return "HOLD", pose
    if x/z < -0.08:
        return "LEFT", pose
    if x/z > 0.08:
        return "RIGHT", pose
    return "APPROACH", pose
