#pragma once
#include "dronevision/leader.hpp"
#include <opencv2/core.hpp>
namespace dronevision {
LeaderSample observe_leader(const cv::Mat& image,const Profile& p,std::int64_t sequence,
                            double capture,const cv::Mat& previous={});
}
