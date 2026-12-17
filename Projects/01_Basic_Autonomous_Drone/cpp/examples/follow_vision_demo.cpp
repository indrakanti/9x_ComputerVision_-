#include "dronevision/follow.hpp"
#include "dronevision/target.hpp"
#include <iostream>
#include <vector>

int main() {
    using namespace dronevision;
    const cv::Rect right(70,40,20,20), center(40,40,20,20), near(20,20,60,60);
    const cv::Rect clipped(0,40,20,20);
    const std::vector<cv::Rect> boxes{right,right,{},right,right,center,center,clipped,near};
    Follower follower;
    for (std::size_t i = 0; i < boxes.size(); ++i) {
        cv::Mat frame(100,100,CV_8UC3,cv::Scalar(0,0,0));
        if (!boxes[i].empty()) frame(boxes[i]).setTo(cv::Scalar(0,255,255));
        const auto target = detect(frame);
        std::optional<Observation> obs;
        if (target) obs = Observation{target->centroid.x,frame.cols,target->coverage,
                                      target->clipped};
        if (i) std::cout << ',';
        std::cout << follower.update(obs).action;
    }
    std::cout << '\n';
}
