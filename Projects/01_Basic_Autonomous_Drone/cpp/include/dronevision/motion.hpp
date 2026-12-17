#pragma once
#include <opencv2/core.hpp>
#include <string>
#include <vector>

namespace dronevision {
struct Tracks {
    int detected=0;
    std::vector<cv::Point2f> before,after;
};
struct Motion {
    int detected=0,tracked=0,inliers=0;
    double dx=0,dy=0,scale=1;
    bool confident=false;
};
Tracks track(const cv::Mat& previous,const cv::Mat& current);
Motion estimate_motion(const cv::Mat& previous,const cv::Mat& current);
double barrier_fraction(const cv::Mat& image);
std::string perception_advice(bool fresh,const Motion& motion,double red_fraction);
}
