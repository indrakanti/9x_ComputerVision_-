import numpy as np

from dronevision.markers import detect_markers, generate_marker

frame = np.full((200, 200), 255, dtype=np.uint8)
frame[40:160, 40:160] = generate_marker(7)
ids = [m.id for m in detect_markers(frame)]
assert ids == [7]
print(ids)
