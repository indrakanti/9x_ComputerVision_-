#pragma once
#include <opencv2/core.hpp>
#include <optional>
#include <string>

namespace dronevision {
struct Target {
    cv::Rect bbox;
    cv::Point2d centroid;
    int pixels;
    double coverage;
    bool clipped;
};
cv::Mat yellow_mask(const cv::Mat& image,
                    cv::Vec3i lower = {22,120,100}, cv::Vec3i upper = {45,255,255});
cv::Mat clean_mask(const cv::Mat& mask, int kernel_size = 3);
std::optional<Target> locate(const cv::Mat& mask, int min_pixels = 25);
std::optional<Target> detect(const cv::Mat& image, int min_pixels = 25);
std::string approach_decision(const std::optional<Target>& target,
                              double stop_percent = 30.0);
}
