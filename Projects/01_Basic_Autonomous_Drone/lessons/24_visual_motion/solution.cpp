#include "dronevision/motion.hpp"
#include <opencv2/imgproc.hpp>
#include <cmath>
#include <iostream>
int main() {
    cv::Mat a(240,320,CV_8UC1,cv::Scalar(25)),b;
    for (int y=30;y<=210;y+=30) for (int x=30;x<=290;x+=35) {
        cv::rectangle(a,{x,y},{x+10,y+9},cv::Scalar(100+(x*3+y*7)%150),-1);
        cv::circle(a,{x+16,y+13},3,cv::Scalar(230),-1);
    }
    cv::warpAffine(a,b,cv::getRotationMatrix2D({159.5f,119.5f},0,1.1),{320,240},
                   cv::INTER_LINEAR,cv::BORDER_CONSTANT,cv::Scalar(25));
    const auto m=dronevision::estimate_motion(a,b);
    std::cout<<m.scale<<'\n';
    return m.confident && std::abs(m.scale-1.1)<0.02 ? 0 : 1;
}
