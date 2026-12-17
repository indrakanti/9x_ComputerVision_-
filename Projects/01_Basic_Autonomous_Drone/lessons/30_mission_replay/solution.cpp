#include "dronevision/mission_vision.hpp"
#include <opencv2/imgproc.hpp>
#include <iostream>
int main() {
    using namespace dronevision;
    const auto c=synthetic_camera();
    const Waypoint w{"marker",7};
    cv::Mat image(480,640,CV_8UC3,cv::Scalar(255,255,255)),bgr;
    cv::cvtColor(generate_marker(7,240),bgr,cv::COLOR_GRAY2BGR);
    bgr.copyTo(image(cv::Rect(200,120,240,240)));
    const auto e=observe(image,w,c);
    if (!e || e->action!="ARRIVED") return 1;
    // Only typed marker evidence: independent motion-health tests are in the demo.
    Mission mission({w});
    mission.start(0);
    Decision d;
    for (int i=1;i<=4;++i)
        d=mission.update(i/10.0+0.01,Sample{i,i/10.0,"OBSERVE",e});
    std::cout<<d.state<<' '<<d.action<<'\n';
    return d.state=="COMPLETE"?0:1;
}
