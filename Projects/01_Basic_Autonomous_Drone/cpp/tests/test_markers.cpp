#include "dronevision/markers.hpp"
#include <opencv2/calib3d.hpp>
#include <cmath>
#include <iostream>
#include <stdexcept>

static void require(bool ok) {
    if (!ok) throw std::runtime_error("Marker assertion failed");
}
int main() {
    try {
        using namespace dronevision;
        const auto [c,rms]=synthetic_calibration();
        require(rms<0.01 && std::abs(c.matrix.at<double>(0,0)-600)<2 &&
                std::abs(c.matrix.at<double>(1,1)-600)<2);
        const auto camera=synthetic_camera();
        cv::Mat frame(480,640,CV_8UC1,cv::Scalar(255));
        generate_marker(7).copyTo(frame(cv::Rect(260,180,120,120)));
        auto result=marker_advice(frame,camera);
        require(result.first=="APPROACH" && result.second);
        require(std::abs(result.second->translation[2]-0.6)<0.02);
        require(result.second->rms_px<0.01);
        generate_marker(7).copyTo(frame(cv::Rect(100,180,120,120)));
        require(marker_advice(frame,camera).first=="HOLD");
        frame.setTo(cv::Scalar(255));
        require(marker_advice(frame,camera).first=="HOLD");
        const cv::Vec3d t(0.05,-0.02,0.8), r(0.2,-0.1,0.15);
        const std::vector<cv::Point3f> obj{{-0.06f,-0.06f,0},{0.06f,-0.06f,0},
                                         {0.06f,0.06f,0},{-0.06f,0.06f,0}};
        std::vector<cv::Point2f> points;
        cv::projectPoints(obj,r,t,camera.matrix,camera.distortion,points);
        const auto p=estimate_pose({7,points},camera,0.12);
        require(p && cv::norm(p->translation-t)<1e-5 && cv::norm(p->rotation-r)<1e-4);
        require(!estimate_pose({7,std::vector<cv::Point2f>(4)},camera,0.12));
        std::cout<<"Marker tests passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
