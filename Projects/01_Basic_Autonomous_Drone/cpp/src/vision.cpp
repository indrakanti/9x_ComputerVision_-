#include "dronevision/vision.hpp"
#include <opencv2/imgproc.hpp>
#include <stdexcept>

namespace dronevision {
void validate_bgr(const cv::Mat& image) {
    if (image.empty() || image.dims != 2 || image.type() != CV_8UC3)
        throw std::invalid_argument("Expected nonempty uint8 BGR image");
}
cv::Mat synthetic_scene() {
    cv::Mat image(60, 80, CV_8UC3, cv::Scalar(0, 0, 0));
    image(cv::Rect(40, 0, 40, 30)).setTo(cv::Scalar(255, 0, 0));
    image(cv::Rect(0, 30, 40, 30)).setTo(cv::Scalar(0, 255, 0));
    image(cv::Rect(40, 30, 40, 30)).setTo(cv::Scalar(0, 255, 255));
    return image;
}
cv::Vec3b pixel_bgr(const cv::Mat& image, int x, int y) {
    validate_bgr(image);
    if (x < 0 || y < 0 || x >= image.cols || y >= image.rows)
        throw std::invalid_argument("Pixel outside image");
    return image.at<cv::Vec3b>(y, x);
}
static cv::Mat convert(const cv::Mat& image, int code) {
    validate_bgr(image);
    cv::Mat result;
    cv::cvtColor(image, result, code);
    return result;
}
cv::Mat to_rgb(const cv::Mat& image) { return convert(image, cv::COLOR_BGR2RGB); }
cv::Mat to_gray(const cv::Mat& image) { return convert(image, cv::COLOR_BGR2GRAY); }
cv::Mat to_hsv(const cv::Mat& image) { return convert(image, cv::COLOR_BGR2HSV); }
cv::Mat resize_bgr(const cv::Mat& image, int width, int height) {
    validate_bgr(image);
    if (width < 1 || width > 4096 || height < 1 || height > 4096)
        throw std::invalid_argument("Invalid output dimensions");
    cv::Mat result;
    cv::resize(image, result, {width, height}, 0, 0, cv::INTER_NEAREST);
    return result;
}
}
