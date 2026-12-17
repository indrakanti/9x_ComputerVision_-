#include "dronevision/markers.hpp"
#include <iostream>
int main() {
    const auto camera=dronevision::synthetic_camera();
    cv::Mat frame(480,640,CV_8UC1,cv::Scalar(255));
    dronevision::generate_marker(7).copyTo(frame(cv::Rect(100,180,120,120)));
    auto action=dronevision::marker_advice(frame,camera).first;
    std::cout<<action<<'\n';
    if (action!="LEFT") return 1;
    frame.setTo(cv::Scalar(255));
    action=dronevision::marker_advice(frame,camera).first;
    std::cout<<action<<'\n';
    return action=="HOLD" ? 0 : 1;
}
