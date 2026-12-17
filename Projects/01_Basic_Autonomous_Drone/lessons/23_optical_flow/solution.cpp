#include "dronevision/motion.hpp"
#include <opencv2/imgproc.hpp>
#include <algorithm>
#include <cmath>
#include <iostream>
int main() {
    cv::Mat a(240,320,CV_8UC1,cv::Scalar(25)),b;
    for (int y=30;y<=210;y+=30) for (int x=30;x<=290;x+=35)
        cv::rectangle(a,{x,y},{x+10,y+9},cv::Scalar(100+(x*3+y*7)%150),-1);
    const cv::Mat matrix=(cv::Mat_<double>(2,3)<<1,0,5,0,1,-3);
    cv::warpAffine(a,b,matrix,{320,240});
    const auto m=dronevision::track(a,b);
    if (m.before.size()<12) return 1;
    std::vector<float> dx,dy;
    for (std::size_t i=0;i<m.before.size();++i) {
        dx.push_back(m.after[i].x-m.before[i].x);
        dy.push_back(m.after[i].y-m.before[i].y);
    }
    std::sort(dx.begin(),dx.end()); std::sort(dy.begin(),dy.end());
    const float x=dx[dx.size()/2],y=dy[dy.size()/2];
    std::cout<<m.detected<<' '<<dx.size()<<' '<<x<<' '<<y<<'\n';
    return std::abs(x-5)<0.3 && std::abs(y+3)<0.3 ? 0 : 1;
}
