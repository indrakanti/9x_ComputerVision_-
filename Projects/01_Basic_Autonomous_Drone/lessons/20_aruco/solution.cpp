#include "dronevision/markers.hpp"
#include <iostream>
int main() {
    cv::Mat frame(200,200,CV_8UC1,cv::Scalar(255));
    dronevision::generate_marker(7).copyTo(frame(cv::Rect(40,40,120,120)));
    const auto markers=dronevision::detect_markers(frame);
    if (markers.size()!=1 || markers[0].id!=7) return 1;
    std::cout<<markers[0].id<<'\n';
}
