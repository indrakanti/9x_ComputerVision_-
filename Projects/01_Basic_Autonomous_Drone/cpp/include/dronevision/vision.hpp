#pragma once
#include <opencv2/core.hpp>

namespace dronevision {
void validate_bgr(const cv::Mat& image);
cv::Mat synthetic_scene();
cv::Vec3b pixel_bgr(const cv::Mat& image, int x, int y);
cv::Mat to_rgb(const cv::Mat& image);
cv::Mat to_gray(const cv::Mat& image);
cv::Mat to_hsv(const cv::Mat& image);
cv::Mat resize_bgr(const cv::Mat& image, int width, int height);
}
