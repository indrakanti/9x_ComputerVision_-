#include "dronevision/motion.hpp"
#include <opencv2/calib3d.hpp>
#include <opencv2/imgproc.hpp>
#include <opencv2/video/tracking.hpp>
#include <cmath>
#include <set>
#include <stdexcept>

namespace dronevision {
static cv::Mat gray(const cv::Mat& image) {
    if (image.empty() || (image.type()!=CV_8UC1 && image.type()!=CV_8UC3))
        throw std::invalid_argument("Expected nonempty uint8 image");
    if (image.channels()==1) return image;
    cv::Mat result;
    cv::cvtColor(image,result,cv::COLOR_BGR2GRAY);
    return result;
}
Tracks track(const cv::Mat& previous,const cv::Mat& current) {
    const auto a=gray(previous), b=gray(current);
    if (a.size()!=b.size() || a.cols<32 || a.rows<32)
        throw std::invalid_argument("Frame size mismatch or too small");
    std::vector<cv::Point2f> points,nxt,back,p,q;
    cv::goodFeaturesToTrack(a,points,200,0.01,8);
    Tracks result;
    result.detected=static_cast<int>(points.size());
    if (points.empty()) return result;
    std::vector<unsigned char> status;
    std::vector<float> error;
    cv::calcOpticalFlowPyrLK(a,b,points,nxt,status,error);
    for (std::size_t i=0;i<points.size();++i) {
        const auto v=nxt[i];
        if (status[i] && std::isfinite(v.x) && std::isfinite(v.y) &&
            v.x>=1 && v.x<a.cols-1 && v.y>=1 && v.y<a.rows-1) {
            p.push_back(points[i]);
            q.push_back(v);
        }
    }
    if (p.empty()) return result;
    cv::calcOpticalFlowPyrLK(b,a,q,back,status,error);
    for (std::size_t i=0;i<p.size();++i) {
        if (status[i] && cv::norm(back[i]-p[i])<=1) {
            result.before.push_back(p[i]);
            result.after.push_back(q[i]);
        }
    }
    return result;
}
Motion estimate_motion(const cv::Mat& previous,const cv::Mat& current) {
    const auto matches=track(previous,current);
    Motion result;
    result.detected=matches.detected;
    result.tracked=static_cast<int>(matches.before.size());
    if (result.tracked<12 || result.tracked<0.5*result.detected) return result;
    cv::Mat mask;
    const auto a=cv::estimateAffinePartial2D(matches.before,matches.after,mask,cv::RANSAC,2,1000);
    if (a.empty() || mask.empty() || !cv::checkRange(a)) return result;
    result.inliers=cv::countNonZero(mask);
    if (result.inliers<12 || result.inliers<0.75*result.tracked) return result;
    const int h=previous.rows,w=previous.cols;
    std::set<int> quadrants;
    for (std::size_t i=0;i<matches.before.size();++i) {
        if (!mask.at<unsigned char>(static_cast<int>(i))) continue;
        const auto p=matches.before[i];
        quadrants.insert((p.x>=w/2.0?1:0)+(p.y>=h/2.0?2:0));
    }
    if (quadrants.size()<3) return result;
    const double scale=std::hypot(a.at<double>(0,0),a.at<double>(1,0));
    if (scale<0.5 || scale>2) return result;
    const double x=(w-1)/2.0,y=(h-1)/2.0;
    result.dx=a.at<double>(0,0)*x+a.at<double>(0,1)*y+a.at<double>(0,2)-x;
    result.dy=a.at<double>(1,0)*x+a.at<double>(1,1)*y+a.at<double>(1,2)-y;
    result.scale=scale;
    result.confident=true;
    return result;
}
double barrier_fraction(const cv::Mat& image) {
    if (image.type()!=CV_8UC3 || image.rows<32 || image.cols<32)
        throw std::invalid_argument("Expected BGR image at least 32x32");
    const int x=image.cols/4,y=image.rows/4;
    const cv::Rect roi(x,y,3*image.cols/4-x,3*image.rows/4-y);
    cv::Mat hsv,low,high,mask;
    cv::cvtColor(image(roi),hsv,cv::COLOR_BGR2HSV);
    cv::inRange(hsv,cv::Scalar(0,120,100),cv::Scalar(10,255,255),low);
    cv::inRange(hsv,cv::Scalar(170,120,100),cv::Scalar(179,255,255),high);
    cv::bitwise_or(low,high,mask);
    return cv::countNonZero(mask)/static_cast<double>(mask.total());
}
std::string perception_advice(bool fresh,const Motion& motion,double red_fraction) {
    if (!fresh || !std::isfinite(red_fraction) || red_fraction<0 || red_fraction>1)
        return "HOLD";
    if (red_fraction>=0.15) return "STOP_RED";
    if (!motion.confident || !std::isfinite(motion.scale) || motion.scale<0.5 || motion.scale>2)
        return "HOLD";
    return motion.scale>=1.06 ? "STOP_EXPANSION" : "OBSERVE";
}
}
