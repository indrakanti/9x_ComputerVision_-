#include "dronevision/camera.hpp"
#include <opencv2/imgproc.hpp>
#include <algorithm>
#include <stdexcept>

namespace dronevision {
cv::Mat synthetic_frame(int width, int height) {
    if (width < 16 || height < 16 || width > 4096 || height > 4096)
        throw std::invalid_argument("Unsupported frame dimensions");
    cv::Mat frame(height, width, CV_8UC3, cv::Scalar(0, 0, 0));
    cv::circle(frame, {width / 2, height / 2},
               std::max(1, std::min(width, height) / 8), {0, 255, 255}, -1);
    return frame;
}
}
