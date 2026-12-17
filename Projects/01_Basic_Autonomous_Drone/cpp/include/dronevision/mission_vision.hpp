#pragma once
#include "dronevision/mission.hpp"
#include "dronevision/markers.hpp"

namespace dronevision {
std::optional<Evidence> observe(const cv::Mat& image,const Waypoint& expected,
                                const CameraCal& camera,double marker_side_m=0.12);
Sample sample_from_frames(const cv::Mat& previous,const cv::Mat& current,
                          const Waypoint& expected,const CameraCal& camera,
                          std::int64_t sequence,double capture);
}
