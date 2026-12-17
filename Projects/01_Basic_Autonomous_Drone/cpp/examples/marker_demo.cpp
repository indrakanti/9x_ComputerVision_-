#include "dronevision/markers.hpp"
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <iomanip>
#include <iostream>
#include <stdexcept>

using namespace dronevision;
static cv::Mat scene(const std::string& name) {
    cv::Mat frame(480,640,CV_8UC1,cv::Scalar(255));
    auto place=[&](int id,int x,int y,int size) {
        generate_marker(id,size).copyTo(frame(cv::Rect(x,y,size,size)));
    };
    if (name=="left") place(7,100,180,120);
    else if (name=="center") place(7,260,180,120);
    else if (name=="right") place(7,420,180,120);
    else if (name=="near") place(7,200,120,240);
    else if (name=="wrong") place(8,260,180,120);
    else if (name=="duplicate") { place(7,100,180,120); place(7,420,180,120); }
    else if (name=="high") place(7,260,40,120);
    return frame;
}
static void print_advice(const std::string& name,const cv::Mat& img,
                         const CameraCal& c,int id=7,double side=0.12) {
    const auto result=marker_advice(img,c,id,side);
    const auto t=result.second ? result.second->translation : cv::Vec3d(0,0,0);
    std::cout<<name<<','<<result.first<<','<<std::fixed<<std::setprecision(6)
             <<t[0]<<','<<t[1]<<','<<t[2]<<'\n';
}
int main(int argc,char** argv) {
    try {
        if (argc<2) throw std::invalid_argument("Use demo, calibration-demo, generate, calibrate, image");
        const std::string mode=argv[1];
        if (mode=="demo" && argc==2) {
            for (const std::string name:{"left","center","right","near","wrong","duplicate","lost","high"})
                print_advice(name,scene(name),synthetic_camera());
        } else if (mode=="calibration-demo" && argc==2) {
            const auto [c,rms]=synthetic_calibration();
            std::cout<<std::fixed<<std::setprecision(6)<<c.matrix.at<double>(0,0)<<','
                     <<c.matrix.at<double>(1,1)<<','<<rms<<'\n';
        } else if (mode=="generate" && argc==4) {
            cv::Mat marked;
            cv::copyMakeBorder(generate_marker(std::stoi(argv[2]),600),marked,
                               100,100,100,100,cv::BORDER_CONSTANT,cv::Scalar(255));
            if (!cv::imwrite(argv[3],marked)) throw std::runtime_error("Cannot write marker");
        } else if (mode=="calibrate" && argc>=5) {
            const std::vector<std::string> paths(argv+4,argv+argc);
            const auto [c,rms]=calibrate_images(paths,std::stod(argv[3]));
            save_camera(argv[2],c);
            std::cout<<"Calibration RMS (px): "<<rms<<'\n';
        } else if (mode=="image" && argc==6) {
            const auto img=cv::imread(argv[3]);
            if (img.empty()) throw std::runtime_error("Cannot read image");
            print_advice("image",img,load_camera(argv[2]),std::stoi(argv[4]),std::stod(argv[5]));
        } else throw std::invalid_argument("Invalid arguments");
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
