#include "dronevision/target.hpp"
#include "dronevision/vision.hpp"
#include <opencv2/imgproc.hpp>
#include <cmath>
#include <stdexcept>
#include <tuple>
#include <vector>

namespace dronevision {
static void validate_mask(const cv::Mat& mask) {
    if (mask.empty() || mask.dims != 2 || mask.type() != CV_8UC1)
        throw std::invalid_argument("Expected nonempty uint8 mask");
    cv::Mat invalid = (mask != 0) & (mask != 255);
    if (cv::countNonZero(invalid)) throw std::invalid_argument("Expected binary mask");
}
cv::Mat yellow_mask(const cv::Mat& image, cv::Vec3i lower, cv::Vec3i upper) {
    const cv::Vec3i limits(179,255,255);
    for (int i=0; i<3; ++i)
        if (lower[i]<0 || lower[i]>upper[i] || upper[i]>limits[i])
            throw std::invalid_argument("Invalid HSV bounds");
    cv::Mat mask;
    cv::inRange(to_hsv(image), cv::Scalar(lower[0],lower[1],lower[2]),
                cv::Scalar(upper[0],upper[1],upper[2]), mask);
    return mask;
}
cv::Mat clean_mask(const cv::Mat& mask, int kernel_size) {
    validate_mask(mask);
    if (kernel_size<1 || kernel_size>31 || kernel_size%2==0)
        throw std::invalid_argument("Invalid kernel size");
    const auto kernel = cv::getStructuringElement(cv::MORPH_RECT,{kernel_size,kernel_size});
    cv::Mat result;
    cv::morphologyEx(mask,result,cv::MORPH_OPEN,kernel);
    cv::morphologyEx(result,result,cv::MORPH_CLOSE,kernel);
    return result;
}
std::optional<Target> locate(const cv::Mat& mask, int min_pixels) {
    validate_mask(mask);
    if (min_pixels<1) throw std::invalid_argument("Invalid minimum pixels");
    std::vector<std::vector<cv::Point>> contours;
    cv::findContours(mask.clone(),contours,cv::RETR_EXTERNAL,cv::CHAIN_APPROX_SIMPLE);
    std::optional<Target> best;
    for (std::size_t i=0; i<contours.size(); ++i) {
        const auto box = cv::boundingRect(contours[i]);
        cv::Mat component = cv::Mat::zeros(mask.size(),CV_8UC1);
        cv::drawContours(component,contours,static_cast<int>(i),cv::Scalar(255),cv::FILLED);
        cv::bitwise_and(component,mask,component);
        const auto m = cv::moments(component,true);
        const int pixels = static_cast<int>(m.m00);
        if (pixels<min_pixels) continue;
        Target t{box,{m.m10/pixels,m.m01/pixels},pixels,
                 100.0*pixels/static_cast<double>(mask.total()),
                 box.x==0 || box.y==0 || box.br().x==mask.cols || box.br().y==mask.rows};
        const auto key = [](const Target& v) {
            return std::make_tuple(-v.pixels,v.bbox.x,v.bbox.y,v.bbox.width,v.bbox.height);
        };
        if (!best || key(t)<key(*best)) best=t;
    }
    return best;
}
std::optional<Target> detect(const cv::Mat& image, int min_pixels) {
    return locate(clean_mask(yellow_mask(image)),min_pixels);
}
std::string approach_decision(const std::optional<Target>& target, double stop_percent) {
    if (!std::isfinite(stop_percent) || stop_percent<=0 || stop_percent>100)
        throw std::invalid_argument("Invalid stop percentage");
    if (!target || target->clipped || !std::isfinite(target->coverage) ||
        target->coverage<=0 || target->coverage>100) return "HOLD";
    return target->coverage>=stop_percent ? "STOP" : "APPROACH";
}
}
