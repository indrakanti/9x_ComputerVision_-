#include "dronevision/target.hpp"
#include <iostream>
#include <stdexcept>

void require(bool value) {
    if (!value) throw std::runtime_error("Target assertion failed");
}
int main() {
    try {
        using namespace dronevision;
        cv::Mat image(100,100,CV_8UC3,cv::Scalar(0,0,0));
        image(cv::Rect(40,40,20,20)).setTo(cv::Scalar(0,255,255));
        image.at<cv::Vec3b>(5,5)={0,255,255};
        auto raw=yellow_mask(image);
        require(cv::countNonZero(raw)==401);
        auto clean=clean_mask(raw);
        require(cv::countNonZero(clean)==400);
        auto t=locate(clean);
        require(t && t->bbox==cv::Rect(40,40,20,20) && t->pixels==400);
        require(t->centroid==cv::Point2d(49.5,49.5));
        require(approach_decision(t)=="APPROACH");
        require(approach_decision(t,4)=="STOP");
        require(approach_decision(std::nullopt)=="HOLD");
        t->clipped=true;
        require(approach_decision(t)=="HOLD");
        bool rejected=false;
        try { clean_mask(raw,2); } catch(const std::invalid_argument&) { rejected=true; }
        require(rejected);
        std::cout<<"Target tests passed\n";
        return 0;
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
