#include "dronevision/markers.hpp"
#include <opencv2/aruco.hpp>
#include <opencv2/calib3d.hpp>
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <cmath>
#include <stdexcept>

namespace dronevision {
void CameraCal::validate() const {
    if (width<=0 || height<=0 || matrix.rows!=3 || matrix.cols!=3 ||
        matrix.type()!=CV_64F || distortion.total()!=5 || distortion.type()!=CV_64F ||
        !cv::checkRange(matrix) || !cv::checkRange(distortion) ||
        matrix.at<double>(0,0)<=0 || matrix.at<double>(1,1)<=0 ||
        std::abs(matrix.at<double>(2,0))>1e-8 || std::abs(matrix.at<double>(2,1))>1e-8 ||
        std::abs(matrix.at<double>(2,2)-1)>1e-8)
        throw std::invalid_argument("Invalid camera calibration");
}
CameraCal synthetic_camera() {
    return {640,480,(cv::Mat_<double>(3,3)<<600,0,319.5,0,600,239.5,0,0,1),
            cv::Mat::zeros(1,5,CV_64F)};
}
static std::vector<cv::Point3f> board_points(double square_m) {
    if (!std::isfinite(square_m) || square_m<=0) throw std::invalid_argument("Invalid square");
    std::vector<cv::Point3f> points;
    for (int y=0;y<6;++y) for (int x=0;x<9;++x)
        points.emplace_back(static_cast<float>(x*square_m),static_cast<float>(y*square_m),0);
    return points;
}
static std::pair<CameraCal,double> calibrate_views(
    const std::vector<std::vector<cv::Point2f>>& points, cv::Size size, double square_m) {
    const auto obj=board_points(square_m);
    if (points.size()<8 || size.width<=0 || size.height<=0)
        throw std::invalid_argument("Need eight diverse views");
    CameraCal camera{size.width,size.height,{},{}};
    std::vector<cv::Mat> r,t;
    const double rms=cv::calibrateCamera(
        std::vector<std::vector<cv::Point3f>>(points.size(),obj),points,size,
        camera.matrix,camera.distortion,r,t);
    camera.validate();
    if (!std::isfinite(rms)) throw std::runtime_error("Invalid RMS");
    return {camera,rms};
}
std::pair<CameraCal,double> synthetic_calibration() {
    const auto c=synthetic_camera();
    const auto obj=board_points(0.025);
    std::vector<std::vector<cv::Point2f>> points;
    for (int i=0;i<10;++i) {
        const cv::Vec3d r(0.12*(i%3-1),0.15*(i%4-1.5),0.04*i);
        const cv::Vec3d t(-0.10+0.01*(i%3),-0.07+0.01*(i%4),0.55+0.04*i);
        std::vector<cv::Point2f> p;
        cv::projectPoints(obj,r,t,c.matrix,c.distortion,p);
        points.push_back(p);
    }
    return calibrate_views(points,{c.width,c.height},0.025);
}
std::pair<CameraCal,double> calibrate_images(const std::vector<std::string>& paths,
                                            double square_m) {
    cv::Size size;
    std::vector<std::vector<cv::Point2f>> points;
    for (const auto& path:paths) {
        const auto gray=cv::imread(path,cv::IMREAD_GRAYSCALE);
        if (gray.empty()) throw std::invalid_argument("Unreadable image");
        if (size.area()>0 && gray.size()!=size) throw std::invalid_argument("Size mismatch");
        size=gray.size();
        std::vector<cv::Point2f> corners;
        if (cv::findChessboardCorners(gray,{9,6},corners)) {
            cv::cornerSubPix(gray,corners,{5,5},{-1,-1},
                {cv::TermCriteria::EPS|cv::TermCriteria::COUNT,30,0.001});
            points.push_back(corners);
        }
    }
    return calibrate_views(points,size,square_m);
}
void save_camera(const std::string& path, const CameraCal& c) {
    c.validate();
    cv::FileStorage fs(path,cv::FileStorage::WRITE);
    if (!fs.isOpened()) throw std::runtime_error("Cannot write calibration");
    fs<<"width"<<c.width<<"height"<<c.height<<"matrix"<<c.matrix
      <<"distortion"<<c.distortion.reshape(1,1);
}
CameraCal load_camera(const std::string& path) {
    cv::FileStorage fs(path,cv::FileStorage::READ);
    if (!fs.isOpened()) throw std::runtime_error("Cannot read calibration");
    CameraCal c{};
    fs["width"]>>c.width; fs["height"]>>c.height;
    fs["matrix"]>>c.matrix; fs["distortion"]>>c.distortion;
    c.validate();
    return c;
}
cv::Mat generate_marker(int id,int pixels) {
    if (id<0 || id>=50 || pixels<24) throw std::invalid_argument("Invalid marker");
    cv::Mat image;
#if CV_VERSION_MAJOR == 4 && CV_VERSION_MINOR < 7
    cv::aruco::drawMarker(cv::aruco::getPredefinedDictionary(cv::aruco::DICT_4X4_50),
                          id,pixels,image);
#else
    cv::aruco::generateImageMarker(cv::aruco::getPredefinedDictionary(cv::aruco::DICT_4X4_50),
                                  id,pixels,image);
#endif
    return image;
}
std::vector<Marker> detect_markers(const cv::Mat& image) {
    if (image.empty() || (image.type()!=CV_8UC1 && image.type()!=CV_8UC3))
        throw std::invalid_argument("Expected grayscale or BGR image");
    cv::Mat gray;
    if (image.channels()==3) cv::cvtColor(image,gray,cv::COLOR_BGR2GRAY);
    else gray=image;
    std::vector<int> ids;
    std::vector<std::vector<cv::Point2f>> corners;
#if CV_VERSION_MAJOR == 4 && CV_VERSION_MINOR < 7
    cv::aruco::detectMarkers(gray,cv::aruco::getPredefinedDictionary(cv::aruco::DICT_4X4_50),
                             corners,ids);
#else
    cv::aruco::ArucoDetector detector(cv::aruco::getPredefinedDictionary(cv::aruco::DICT_4X4_50));
    detector.detectMarkers(gray,corners,ids);
#endif
    std::vector<Marker> result;
    for (std::size_t i=0;i<ids.size();++i) result.push_back({ids[i],corners[i]});
    return result;
}
std::optional<MarkerPose> estimate_pose(const Marker& marker,const CameraCal& c,double side_m) {
    c.validate();
    if (!std::isfinite(side_m) || side_m<=0) throw std::invalid_argument("Invalid marker side");
    const auto& pts=marker.corners;
    if (pts.size()!=4) return std::nullopt;
    for (const auto& p:pts)
        if (!std::isfinite(p.x) || !std::isfinite(p.y) || p.x<1 || p.y<1 ||
            p.x>=c.width-1 || p.y>=c.height-1) return std::nullopt;
    if (cv::contourArea(pts)<25 || !cv::isContourConvex(pts)) return std::nullopt;
    const double h=side_m/2;
    const std::vector<cv::Point3d> obj{{-h,-h,0},{h,-h,0},{h,h,0},{-h,h,0}};
    std::vector<cv::Point2d> image_pts(pts.begin(),pts.end());
    cv::Vec3d r,t;
    if (!cv::solvePnP(obj,image_pts,c.matrix,c.distortion,r,t,false,cv::SOLVEPNP_ITERATIVE) ||
        !cv::checkRange(cv::Mat(r)) || !cv::checkRange(cv::Mat(t))) return std::nullopt;
    cv::Matx33d rotation;
    cv::Rodrigues(r,rotation);
    for (const auto& p:obj)
        if ((rotation*cv::Vec3d(p.x,p.y,p.z)+t)[2]<=0) return std::nullopt;
    std::vector<cv::Point2d> projected;
    cv::projectPoints(obj,r,t,c.matrix,c.distortion,projected);
    double sum=0;
    for (std::size_t i=0;i<4;++i) {
        const auto delta=projected[i]-image_pts[i];
        sum+=delta.dot(delta);
    }
    const double rms=std::sqrt(sum/4);
    if (!std::isfinite(rms) || rms>2) return std::nullopt;
    return MarkerPose{t,r,rms};
}
std::pair<std::string,std::optional<MarkerPose>> marker_advice(
    const cv::Mat& image,const CameraCal& c,int id,double side_m) {
    c.validate();
    if (image.cols!=c.width || image.rows!=c.height) throw std::invalid_argument("Size mismatch");
    std::optional<Marker> candidate;
    for (const auto& m:detect_markers(image)) if (m.id==id) {
        if (candidate) return {"HOLD",std::nullopt};
        candidate=m;
    }
    if (!candidate) return {"HOLD",std::nullopt};
    const auto pose=estimate_pose(*candidate,c,side_m);
    if (!pose) return {"HOLD",std::nullopt};
    const auto t=pose->translation;
    if (t[2]<=0.35) return {"STOP",pose};
    if (std::abs(t[1]/t[2])>0.15) return {"HOLD",pose};
    if (t[0]/t[2]< -0.08) return {"LEFT",pose};
    if (t[0]/t[2]>0.08) return {"RIGHT",pose};
    return {"APPROACH",pose};
}
}
