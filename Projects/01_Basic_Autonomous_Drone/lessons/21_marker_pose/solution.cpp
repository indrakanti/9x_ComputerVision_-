#include "dronevision/markers.hpp"
#include <cmath>
#include <iostream>
int main() {
    cv::Mat frame(480,640,CV_8UC1,cv::Scalar(255));
    dronevision::generate_marker(7).copyTo(frame(cv::Rect(260,180,120,120)));
    const auto marks=dronevision::detect_markers(frame);
    if (marks.size()!=1) return 1;
    const auto p=dronevision::estimate_pose(marks[0],dronevision::synthetic_camera(),0.12);
    if (!p || std::abs(p->translation[2]-0.6)>0.02) return 1;
    std::cout<<p->translation<<' '<<p->rms_px<<'\n';
}
