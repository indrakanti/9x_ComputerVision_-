#pragma once
#include <opencv2/core.hpp>

namespace dronevision {
// BGR synthetic target, deterministic and suitable for offline CV lessons.
cv::Mat synthetic_frame(int width = 640, int height = 480);
}
