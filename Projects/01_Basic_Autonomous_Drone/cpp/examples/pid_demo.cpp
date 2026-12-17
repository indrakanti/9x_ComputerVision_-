#include "dronevision/pid.hpp"
#include <iomanip>
#include <iostream>
#include <vector>

using namespace dronevision;
static void simulate(const std::string& name, Gains gains) {
    PID controller(gains);
    double error=0.7, velocity=0;
    for (int i=0;i<160;++i) {
        const double command=controller.step(error,0.1);
        std::cout << name << ',' << i << ',' << std::fixed << std::setprecision(8)
                  << error << ',' << command << ",,0\n";
        velocity+=0.25*(command/20-velocity);
        error-=0.1*(velocity-0.05);
    }
}
int main() {
    std::cout << "mode,step,error,command,action,forward\n";
    simulate("P",{30,0,0});
    simulate("PID",{});
    SmoothFollower follower;
    const Observation right{80,100,5}, center{49.5,100,10}, near{49.5,100,30};
    const std::vector<std::optional<Observation>> frames{
        right,right,right,right,right,std::nullopt,right,right,right,
        center,center,center,center,near};
    for (std::size_t i=0;i<frames.size();++i) {
        const auto a=follower.update(frames[i],0.1);
        std::cout << "follow," << i << ",0," << a.lateral << ','
                  << a.action << ',' << a.forward << '\n';
    }
}
