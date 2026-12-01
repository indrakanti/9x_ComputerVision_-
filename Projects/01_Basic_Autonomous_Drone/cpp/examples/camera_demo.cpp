#include "dronevision/camera.hpp"
#include "dronevision/tello.hpp"
#include <opencv2/highgui.hpp>
#include <opencv2/videoio.hpp>
#include <chrono>
#include <iostream>

int main(int argc, char** argv) {
    const bool real = argc == 2 && std::string(argv[1]) == "--real";
    if (argc > 1 && !real) return 2;
    std::unique_ptr<dronevision::TelloDrone> drone;
    int status = 0;
    try {
        cv::VideoCapture capture;
        if (real) {
            drone = std::make_unique<dronevision::TelloDrone>(dronevision::udp_transport());
            drone->connect();
            drone->stream_on();
            if (!capture.open("udp://0.0.0.0:11111", cv::CAP_FFMPEG,
                              {cv::CAP_PROP_OPEN_TIMEOUT_MSEC, 5000,
                               cv::CAP_PROP_READ_TIMEOUT_MSEC, 2000}))
                throw std::runtime_error("Cannot open Tello stream; FFmpeg required");
        }
        const auto until = std::chrono::steady_clock::now() + std::chrono::seconds(30);
        while (std::chrono::steady_clock::now() < until) {
            cv::Mat frame;
            if (real) {
                if (!capture.read(frame) || frame.empty())
                    throw std::runtime_error("Camera read failed");
            } else {
                frame = dronevision::synthetic_frame();
            }
            cv::imshow("Grounded preview (BGR)", frame);
            const int key = cv::waitKey(30);
            if (key == 27 || key == 'q') break;
        }
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        status = 1;
    }
    if (drone) {
        try { drone->end(); }
        catch (const std::exception& e) {
            std::cerr << "Stream cleanup failed: " << e.what() << '\n';
            status = 1;
        }
    }
    cv::destroyAllWindows();
    return status;
}
