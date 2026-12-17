#include "dronevision/mission_vision.hpp"
#include "dronevision/capstone.hpp"
#include <stdexcept>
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
static Status status(double t,std::int64_t n,const std::string& f="AIRBORNE") {
    return {80,t,t,f,n,t,true,true,true,false,false,t};
}
static void show(const std::string& name,const Tick& t) {
    std::cout<<name<<','<<t.mission.state<<','<<t.mission.waypoint<<','<<t.safety.state<<','
             <<t.safety.action<<','<<t.safety.reason<<','<<command_for(t.safety)<<'\n';
}
static void replay(const std::string& name,bool hazard) {
    const std::vector<Waypoint> route{{"marker",7},{"yellow",-1},{"marker",8}};
    Controller c(route);
    show(name,c.tick(0,status(0,0,"GROUND"),{},true));
    show(name,c.tick(0.1,status(0.1,1)));
    const auto camera=synthetic_camera();
    int seq=1;
    for (const auto& waypoint:route) for (bool near:{false,false,false,true,true}) {
        ++seq;
        const double t=seq/10.0;
        const auto image=frame(waypoint,near,hazard && seq==4);
        const auto sample=sample_from_frames(image.clone(),image,waypoint,camera,seq,t);
        const auto tick=c.tick(t,status(t,seq),sample);
        show(name,tick);
        if (tick.safety.action=="LAND") {
            show(name,c.tick(t+0.1,status(t+0.1,seq+1,"GROUND")));
            return;
        }
    }
    throw std::runtime_error("Practice route did not request landing");
}
int main() {
    replay("course",false);
    replay("barrier",true);
}
