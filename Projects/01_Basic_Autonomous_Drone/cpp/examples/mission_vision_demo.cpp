#include "dronevision/mission_vision.hpp"
#include <opencv2/imgproc.hpp>
#include <iostream>

using namespace dronevision;
static cv::Mat frame(const Waypoint& waypoint,bool near,bool hazard=false) {
    cv::Mat image(480,640,CV_8UC3,cv::Scalar(255,255,255));
    for (int y=25;y<=440;y+=35) for (int x=25;x<=600;x+=39) {
        const int shade=25+(x*3+y*7)%90;
        cv::rectangle(image,{x,y},{x+10,y+10},cv::Scalar(shade,shade,shade),-1);
    }
    if (waypoint.kind=="marker") {
        const int side=near?240:120,x=(640-side)/2,y=(480-side)/2;
        image(cv::Rect(x-45,y-45,side+90,side+90)).setTo(cv::Scalar(255,255,255));
        cv::Mat bgr;
        cv::cvtColor(generate_marker(waypoint.marker_id,side),bgr,cv::COLOR_GRAY2BGR);
        bgr.copyTo(image(cv::Rect(x,y,side,side)));
    } else {
        const int w=near?360:100,h=near?280:80;
        image(cv::Rect((640-w)/2,(480-h)/2,w,h)).setTo(cv::Scalar(0,255,255));
    }
    if (hazard) image(cv::Rect(220,140,200,200)).setTo(cv::Scalar(0,0,255));
    return image;
}
static void replay(const std::string& name,bool hazard) {
    const std::vector<Waypoint> route{{"marker",7},{"yellow",-1},{"marker",8}};
    Mission mission(route);
    mission.start(0);
    const auto camera=synthetic_camera();
    int seq=0;
    cv::Mat previous;
    for (const auto& waypoint:route) for (bool near:{false,false,false,true,true}) {
        ++seq;
        const auto current=frame(waypoint,near,hazard && seq==3);
        const auto a=(seq==1 || near || waypoint!=route[0])?current.clone():previous;
        const auto sample=sample_from_frames(a,current,waypoint,camera,seq,seq/10.0);
        const auto d=mission.update(seq/10.0+0.01,sample);
        std::cout<<name<<','<<d.state<<','<<d.waypoint<<','<<d.action<<','<<d.reason<<'\n';
        previous=current;
        if (d.state=="ABORTED") return;
    }
}
int main() {
    replay("course",false);
    replay("barrier",true);
}
