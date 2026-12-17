#include "dronevision/mission_vision.hpp"
#include "dronevision/motion.hpp"
#include "dronevision/target.hpp"
#include <cmath>
#include <stdexcept>

namespace dronevision {
std::optional<Evidence> observe(const cv::Mat& image,const Waypoint& expected,
                                const CameraCal& camera,double marker_side_m) {
    if (image.cols!=camera.width || image.rows!=camera.height)
        throw std::invalid_argument("Frame resolution differs from calibration");
    if (expected.kind=="marker") {
        auto [action,pose]=marker_advice(image,camera,expected.marker_id,marker_side_m);
        if (!pose || action=="HOLD") return std::nullopt;
        if (action=="STOP") {
            const auto t=pose->translation;
            if (std::abs(t[0]/t[2])>0.08 || std::abs(t[1]/t[2])>0.15)
                return std::nullopt;
            action="ARRIVED";
        }
        return Evidence{expected,action};
    }
    if (expected.kind!="yellow") throw std::invalid_argument("Unknown landmark");
    const auto t=detect(image);
    if (!t || t->clipped) return std::nullopt;
    const double e=2*(t->centroid.x+0.5)/image.cols-1;
    const double vertical=2*(t->centroid.y+0.5)/image.rows-1;
    if (std::abs(vertical)>0.30) return std::nullopt;
    if (t->coverage>=30) {
        if (std::abs(e)<=0.08) return Evidence{expected,"ARRIVED"};
        return std::nullopt;
    }
    return Evidence{expected,e< -0.08?"LEFT":e>0.08?"RIGHT":"APPROACH"};
}
Sample sample_from_frames(const cv::Mat& previous,const cv::Mat& current,
                          const Waypoint& expected,const CameraCal& camera,
                          std::int64_t sequence,double capture) {
    const auto hazard=perception_advice(true,estimate_motion(previous,current),
                                         barrier_fraction(current));
    return {sequence,capture,hazard,hazard=="OBSERVE"?observe(current,expected,camera):std::nullopt};
}
}
