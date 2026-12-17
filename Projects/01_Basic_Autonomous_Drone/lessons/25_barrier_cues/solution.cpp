#include "dronevision/motion.hpp"
#include <cmath>
#include <iostream>
int main() {
    cv::Mat b(240,320,CV_8UC3,cv::Scalar(25,25,25));
    b(cv::Rect(110,80,100,80)).setTo(cv::Scalar(0,0,255));
    const double red=dronevision::barrier_fraction(b);
    std::cout<<red<<'\n';
    return std::abs(red-8000.0/19200)<1e-6 &&
           dronevision::perception_advice(true,{},red)=="STOP_RED" ? 0 : 1;
}
