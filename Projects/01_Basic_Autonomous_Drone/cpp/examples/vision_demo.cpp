#include "dronevision/vision.hpp"
#include <opencv2/imgcodecs.hpp>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

int main(int argc, char** argv) {
    try {
        if (argc != 2) return 2;
        const std::string mode = argv[1];
        const auto image = dronevision::synthetic_scene();
        if (mode == "pixels") {
            std::cout << "width=" << image.cols << " height=" << image.rows << '\n';
            std::cout << "BGR at (60,45): " << dronevision::pixel_bgr(image,60,45) << '\n';
            if (!cv::imwrite("pixels.png", dronevision::resize_bgr(image,320,240)))
                throw std::runtime_error("Cannot write pixels.png");
        } else if (mode == "colors") {
            const auto hsv = dronevision::to_hsv(image);
            std::cout << "Yellow RGB: " << dronevision::to_rgb(image).at<cv::Vec3b>(45,60) << '\n';
            std::cout << "Yellow HSV: " << hsv.at<cv::Vec3b>(45,60) << '\n';
            std::vector<cv::Mat> channels;
            cv::split(hsv, channels);
            cv::convertScaleAbs(channels[0], channels[0], 255.0/179.0);
            cv::Mat panel;
            cv::hconcat(channels, panel);
            if (!cv::imwrite("gray.png", dronevision::to_gray(image)) ||
                !cv::imwrite("hsv_channels.png", panel))
                throw std::runtime_error("Cannot write color panels");
        } else return 2;
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
