#include "dronevision/camera.hpp"
#include <iostream>

int main() {
    auto frame = dronevision::synthetic_frame();
    if (frame.rows != 480 || frame.cols != 640 || frame.type() != CV_8UC3)
        return 1;
    if (frame.at<cv::Vec3b>(240, 320) != cv::Vec3b(0, 255, 255)) return 2;
    if (frame.at<cv::Vec3b>(0, 0) != cv::Vec3b(0, 0, 0)) return 3;
    std::cout << "Synthetic BGR frame passed\n";
    return 0;
}
