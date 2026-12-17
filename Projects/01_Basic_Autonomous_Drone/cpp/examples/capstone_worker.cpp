#include "dronevision/capstone.hpp"
#include "dronevision/mission_vision.hpp"
#include <iostream>
#include <sstream>
#include <stdexcept>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#include <cstdio>
#endif

using namespace dronevision;
int main(int argc,char** argv) {
    if (argc!=3) { std::cerr<<"Usage: capstone_worker route calibration\n"; return 2; }
#ifdef _WIN32
    _setmode(_fileno(stdin),_O_BINARY);
    _setmode(_fileno(stdout),_O_BINARY);
#endif
    try {
        Controller c(load_route(argv[1]));
        const auto camera=load_camera(argv[2]);
        cv::Mat previous;
        std::int64_t last=-1;
        double previous_at=-1;
        std::string line;
        while (std::getline(std::cin,line)) {
            std::istringstream in(line);
            Status s{};
            double now=0,observed=-1;
            bool start=false;
            int rows=0,cols=0;
            if (!(in>>now>>s.battery>>s.telemetry_at>>s.link_at>>s.flight
                    >>s.frame_sequence>>s.frame_at>>s.operator_ok>>s.clearance_ok
                    >>s.landing_ok>>s.abort>>s.transport_fault>>observed>>start>>rows>>cols))
                throw std::runtime_error("Invalid worker header");
            s.flight_observed_at=observed;
            std::optional<Sample> sample;
            if (rows!=0 || cols!=0) {
                if (rows!=camera.height || cols!=camera.width || rows>2160 || cols>3840)
                    throw std::runtime_error("Invalid worker frame dimensions");
                cv::Mat image(rows,cols,CV_8UC3);
                const auto size=static_cast<std::streamsize>(image.total()*image.elemSize());
                if (!std::cin.read(reinterpret_cast<char*>(image.data),size))
                    throw std::runtime_error("Incomplete worker frame");
                if (s.frame_sequence>last && s.frame_at>previous_at &&
                    s.frame_at<=now && now-s.frame_at<=0.25) {
                    const auto expected=c.expected();
                    if (expected && !previous.empty() && s.frame_at-previous_at<=0.25)
                        sample=sample_from_frames(previous,image,*expected,camera,
                                                  s.frame_sequence,s.frame_at);
                    previous=image;
                    previous_at=s.frame_at;
                    last=s.frame_sequence;
                }
            }
            const auto t=c.tick(now,s,sample,start);
            std::cout<<t.safety.state<<','<<t.safety.action<<','<<t.safety.reason<<','
                <<t.mission.state<<','<<t.mission.waypoint<<','<<command_for(t.safety)<<std::endl;
        }
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n';
        return 1;
    }
}
