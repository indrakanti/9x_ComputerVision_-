#include "dronevision/vision.hpp"
#include <iostream>
#include <stdexcept>

void require(bool value) {
    if (!value) throw std::runtime_error("Vision assertion failed");
}
int main() {
    try {
        using namespace dronevision;
        auto image = synthetic_scene();
        require(image.rows == 60 && image.cols == 80);
        require(pixel_bgr(image, 60, 45) == cv::Vec3b(0,255,255));
        require(to_rgb(image).at<cv::Vec3b>(45,60) == cv::Vec3b(255,255,0));
        require(to_hsv(image).at<cv::Vec3b>(45,60) == cv::Vec3b(30,255,255));
        require(to_gray(image).at<unsigned char>(45,60) == 226);
        auto bigger = resize_bgr(image,160,120);
        require(bigger.rows == 120 && bigger.cols == 160);
        require(pixel_bgr(bigger,120,90) == cv::Vec3b(0,255,255));
        bool rejected = false;
        try { pixel_bgr(image,80,0); }
        catch (const std::invalid_argument&) { rejected = true; }
        require(rejected);
        rejected = false;
        try { to_hsv(cv::Mat{}); }
        catch (const std::invalid_argument&) { rejected = true; }
        require(rejected);
        std::cout << "Vision checks passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
