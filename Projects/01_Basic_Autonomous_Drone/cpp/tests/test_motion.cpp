#include "dronevision/motion.hpp"
#include <opencv2/imgproc.hpp>
#include <cmath>
#include <iostream>
#include <stdexcept>
using namespace dronevision;
static void require(bool ok) {
    if (!ok) throw std::runtime_error("Motion assertion failed");
}
int main() {
    try {
        cv::Mat a(240,320,CV_8UC3,cv::Scalar(25,25,25)),b;
        for (int y=30;y<=210;y+=30) for (int x=30;x<=290;x+=35) {
            const int shade=100+(x*3+y*7)%150;
            cv::rectangle(a,{x,y},{x+10,y+9},cv::Scalar(shade,shade,shade),-1);
            cv::circle(a,{x+16,y+13},3,cv::Scalar(230,230,230),-1);
        }
        const cv::Mat matrix=(cv::Mat_<double>(2,3)<<1,0,5,0,1,-3);
        cv::warpAffine(a,b,matrix,{320,240},cv::INTER_LINEAR,cv::BORDER_CONSTANT,
                       cv::Scalar(25,25,25));
        auto m=estimate_motion(a,b);
        require(m.confident && std::abs(m.dx-5)<0.3 && std::abs(m.dy+3)<0.3);
        require(std::abs(m.scale-1)<0.02);
        cv::warpAffine(a,b,cv::getRotationMatrix2D({159.5f,119.5f},0,1.1),{320,240},
                       cv::INTER_LINEAR,cv::BORDER_CONSTANT,cv::Scalar(25,25,25));
        m=estimate_motion(a,b);
        require(m.confident && std::abs(m.scale-1.1)<0.02);
        require(perception_advice(true,m,0)=="STOP_EXPANSION");
        b=cv::Mat(240,320,CV_8UC3,cv::Scalar(25,25,25));
        require(!estimate_motion(b,b).confident);
        b(cv::Rect(110,80,100,80)).setTo(cv::Scalar(0,0,255));
        require(std::abs(barrier_fraction(b)-8000.0/19200)<1e-8);
        require(perception_advice(true,{},barrier_fraction(b))=="STOP_RED");
        require(perception_advice(false,m,1)=="HOLD");
        std::cout<<"Motion tests passed\n"; return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
