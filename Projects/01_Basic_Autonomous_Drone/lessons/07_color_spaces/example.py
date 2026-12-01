import cv2
import numpy as np

from dronevision.vision import synthetic_scene, to_gray, to_hsv, to_rgb


def main() -> None:
    image = synthetic_scene()
    hsv = to_hsv(image)
    print("Yellow RGB:", to_rgb(image)[45, 60].tolist())
    print("Yellow HSV:", hsv[45, 60].tolist())
    hue, saturation, value = cv2.split(hsv)
    hue = cv2.convertScaleAbs(hue, alpha=255 / 179)
    if not cv2.imwrite("gray.png", to_gray(image)):
        raise RuntimeError("Cannot save gray.png")
    if not cv2.imwrite("hsv_channels.png", np.hstack((hue, saturation, value))):
        raise RuntimeError("Cannot save HSV channels")


if __name__ == "__main__":
    main()
