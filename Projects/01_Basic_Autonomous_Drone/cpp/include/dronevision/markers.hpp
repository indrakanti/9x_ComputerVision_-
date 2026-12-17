#pragma once
#include <opencv2/core.hpp>
#include <optional>
#include <string>
#include <vector>

namespace dronevision {
struct CameraCal {
    int width, height;
    cv::Mat matrix, distortion;
    void validate() const;
};
struct Marker {
    int id;
    std::vector<cv::Point2f> corners;
};
struct MarkerPose {
    cv::Vec3d translation, rotation;
    double rms_px;
};
CameraCal synthetic_camera();
std::pair<CameraCal,double> synthetic_calibration();
std::pair<CameraCal,double> calibrate_images(const std::vector<std::string>& paths,
                                            double square_m);
void save_camera(const std::string& path, const CameraCal& camera);
CameraCal load_camera(const std::string& path);
cv::Mat generate_marker(int id, int pixels=120);
std::vector<Marker> detect_markers(const cv::Mat& image);
std::optional<MarkerPose> estimate_pose(const Marker& marker, const CameraCal& camera,
                                       double side_m);
std::pair<std::string,std::optional<MarkerPose>> marker_advice(
    const cv::Mat& image, const CameraCal& camera, int expected_id=7, double side_m=0.12);
}
