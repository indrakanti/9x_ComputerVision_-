#include "dronevision/leader_vision.hpp"
#include "dronevision/markers.hpp"
#include "dronevision/motion.hpp"
#include <opencv2/imgproc.hpp>
#include <algorithm>
#include <cmath>
namespace dronevision {
LeaderSample observe_leader(const cv::Mat& image,const Profile& p,std::int64_t sequence,
                            double capture,const cv::Mat& previous) {
    LeaderSample result{sequence,capture};
    const double w=image.cols,h=image.rows;
    const auto markers=detect_markers(image);
    std::vector<std::vector<cv::Point2f>> targets,ends;
    for (const auto& m:markers) {
        if (m.id==p.finish_id) ends.push_back(m.corners);
        if (p.target_kind==1 && m.id==p.marker_id) targets.push_back(m.corners);
    }
    if (ends.size()==1) {
        cv::Point2f center{};
        for (const auto& x:ends.front()) center+=x;
        center*=0.25F;
        result.finish=cv::contourArea(ends.front())>=0.01*w*h &&
            std::abs(2*center.x/w-1)<=0.3 && std::abs(2*center.y/h-1)<=0.3;
    }
    if (!previous.empty()) {
        const auto motion=estimate_motion(previous,image);
        result.hazard=motion.confident && motion.scale>=1.06;
    }
    if (p.target_kind==0) {
        cv::Mat hsv,mask;
        cv::cvtColor(image,hsv,cv::COLOR_BGR2HSV);
        if (p.h_min<=p.h_max)
            cv::inRange(hsv,cv::Scalar(p.h_min,p.sat_min,p.val_min),cv::Scalar(p.h_max,255,255),mask);
        else {
            cv::Mat other;
            cv::inRange(hsv,cv::Scalar(p.h_min,p.sat_min,p.val_min),cv::Scalar(179,255,255),mask);
            cv::inRange(hsv,cv::Scalar(0,p.sat_min,p.val_min),cv::Scalar(p.h_max,255,255),other);
            cv::bitwise_or(mask,other,mask);
        }
        cv::morphologyEx(mask,mask,cv::MORPH_OPEN,cv::getStructuringElement(cv::MORPH_RECT,{3,3}));
        std::vector<std::vector<cv::Point>> contours;
        cv::findContours(mask,contours,cv::RETR_EXTERNAL,cv::CHAIN_APPROX_SIMPLE);
        for (const auto& c:contours) if (cv::contourArea(c)>=p.min_area*w*h/1000) {
            std::vector<cv::Point2f> t; for (const auto& v:c) t.emplace_back(v);
            targets.push_back(std::move(t));
        }
    }
    std::sort(targets.begin(),targets.end(),[](const auto& a,const auto& b){
        return cv::contourArea(a)>cv::contourArea(b);
    });
    if (targets.empty() || (targets.size()>1 && (p.target_kind==1 ||
        cv::contourArea(targets[1])>=0.5*cv::contourArea(targets[0])))) return result;
    const auto& c=targets.front();
    const auto box=cv::boundingRect(c);
    const double area=cv::contourArea(c)/(w*h);
    const auto m=cv::moments(c);
    if (box.x>0 && box.y>0 && box.x+box.width<w && box.y+box.height<h &&
        m.m00!=0 && area>=p.min_area/1000.0) {
        result.target=true; result.area=area;
        result.x=2*m.m10/m.m00/w-1; result.y=2*m.m01/m.m00/h-1;
    }
    return result;
}
}
