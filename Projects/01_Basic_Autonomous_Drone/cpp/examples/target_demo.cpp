#include "dronevision/target.hpp"
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <filesystem>
#include <iostream>
#include <stdexcept>

int main(int argc, char** argv) {
    try {
        if (argc != 3) return 2;
        const std::string name=argv[1];
        cv::Mat image(100,100,CV_8UC3,cv::Scalar(0,0,0));
        const cv::Scalar yellow(0,255,255);
        if (name=="far") {
            image(cv::Rect(40,40,20,20)).setTo(yellow);
            image.at<cv::Vec3b>(5,5)={0,255,255};
        } else if (name=="near") image(cv::Rect(20,20,60,60)).setTo(yellow);
        else if (name=="clipped") image(cv::Rect(0,20,40,60)).setTo(yellow);
        else if (name!="lost") {
            image=cv::imread(name);
            if (image.empty()) throw std::runtime_error("Cannot read image");
        }
        const auto raw=dronevision::yellow_mask(image);
        const auto clean=dronevision::clean_mask(raw);
        const auto target=dronevision::locate(clean);
        if (target) cv::rectangle(image,target->bbox,{0,0,255},1);
        const std::filesystem::path out(argv[2]);
        std::filesystem::create_directories(out);
        if (!cv::imwrite((out/"raw.png").string(),raw) ||
            !cv::imwrite((out/"clean.png").string(),clean) ||
            !cv::imwrite((out/"annotated.png").string(),image))
            throw std::runtime_error("Cannot write image");
        std::cout<<"{\"bbox\":";
        if (target) {
            const auto b=target->bbox;
            std::cout<<"["<<b.x<<","<<b.y<<","<<b.width<<","<<b.height<<"]";
        } else std::cout<<"null";
        std::cout<<",\"pixels\":"<<(target?target->pixels:0)
                 <<",\"coverage\":"<<(target?target->coverage:0)<<",\"centroid\":";
        if (target) std::cout<<"["<<target->centroid.x<<","<<target->centroid.y<<"]";
        else std::cout<<"null";
        std::cout<<",\"decision\":\""<<dronevision::approach_decision(target)<<"\"}\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
