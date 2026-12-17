from dronevision.marker_demo import SCENES, scene
from dronevision.markers import marker_advice, synthetic_camera

for name in SCENES:
    print(name, marker_advice(scene(name), synthetic_camera())[0])
