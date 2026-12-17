#include "dronevision/motion.hpp"
#include "dronevision/frame_health.hpp"
#include <opencv2/imgcodecs.hpp>
#include <opencv2/imgproc.hpp>
#include <iomanip>
#include <iostream>
#include <stdexcept>

using namespace dronevision;
static cv::Mat pattern(bool local=false) {
    cv::Mat image(240,320,CV_8UC3,cv::Scalar(25,25,25));
    for (int y=30;y<=210;y+=30) for (int x=30;x<=290;x+=35) {
        if (local && (x>=150 || y>=110)) continue;
        const int shade=100+(x*3+y*7)%150;
        cv::rectangle(image,{x,y},{x+10,y+9},cv::Scalar(shade,shade,shade),-1);
        cv::circle(image,{x+16,y+13},3,cv::Scalar(230,230,230),-1);
    }
    return image;
}
static void analyze(const std::string& name,const cv::Mat& a,const cv::Mat& b,bool fresh) {
    const auto m=estimate_motion(a,b);
    const double red=barrier_fraction(b);
    std::cout<<name<<','<<perception_advice(fresh,m,red)<<','<<static_cast<int>(m.confident)
             <<','<<std::fixed<<std::setprecision(6)<<m.dx<<','<<m.dy<<','<<m.scale<<','<<red<<'\n';
}
int main(int argc,char** argv) {
    try {
        if (argc==1) {
            for (const std::string name:{"static","translate","expand","blank","red",
                                         "side_red","stale","local"}) {
                auto a=pattern(name=="local"),b=a.clone();
                bool fresh=true;
                if (name=="translate") {
                    const cv::Mat matrix=(cv::Mat_<double>(2,3)<<1,0,5,0,1,-3);
                    cv::warpAffine(a,b,matrix,{320,240},cv::INTER_LINEAR,
                                   cv::BORDER_CONSTANT,cv::Scalar(25,25,25));
                } else if (name=="expand") {
                    const auto matrix=cv::getRotationMatrix2D({159.5f,119.5f},0,1.10);
                    cv::warpAffine(a,b,matrix,{320,240},cv::INTER_LINEAR,
                                   cv::BORDER_CONSTANT,cv::Scalar(25,25,25));
                } else if (name=="blank") {
                    a.setTo(cv::Scalar(25,25,25)); b=a.clone();
                } else if (name=="red") b(cv::Rect(110,80,100,80)).setTo(cv::Scalar(0,0,255));
                else if (name=="side_red") b(cv::Rect(0,80,60,80)).setTo(cv::Scalar(0,0,255));
                else if (name=="stale") fresh=false;
                FrameGate gate;
                gate.accept(1,1,1.01);
                analyze(name,a,b,gate.accept(2,1.1,fresh?1.11:2.0));
            }
        } else if (argc==4) {
            const auto a=cv::imread(argv[1]);
            auto b=cv::imread(argv[2]);
            if (a.empty() || b.empty()) throw std::invalid_argument("Cannot read images");
            analyze("pair",a,b,false);
            const auto m=track(a,b);
            for (std::size_t i=0;i<m.before.size();++i)
                cv::arrowedLine(b,m.before[i],m.after[i],cv::Scalar(0,255,0),1);
            if (!cv::imwrite(argv[3],b)) throw std::runtime_error("Cannot write overlay");
        } else throw std::invalid_argument("Use no arguments or previous current overlay");
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
