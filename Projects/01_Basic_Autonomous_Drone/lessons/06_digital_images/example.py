import cv2

from dronevision.vision import pixel_bgr, resize_bgr, synthetic_scene


def main() -> None:
    image = synthetic_scene()
    print(f"width={image.shape[1]} height={image.shape[0]}")
    print(f"BGR at (60,45): {pixel_bgr(image, 60, 45)}")
    if not cv2.imwrite("pixels.png", resize_bgr(image, 320, 240)):
        raise RuntimeError("Cannot save pixels.png")


if __name__ == "__main__":
    main()
