#include "dronevision/follow.hpp"
#include <iostream>
#include <stdexcept>
#include <vector>

using dronevision::Follower;
using dronevision::Observation;

static std::vector<std::string> simulate(double x) {
    Follower follower;
    double coverage = 5;
    std::vector<std::string> trace;
    for (int i = 0; i < 30; ++i) {
        const auto advice = follower.update(Observation{x, 100, coverage});
        trace.push_back(advice.action);
        if (advice.action == "STOP") return trace;
        x -= advice.lateral * 0.8;
        coverage += advice.forward * 0.4;
    }
    throw std::runtime_error("Simulation did not converge");
}
static std::vector<std::string> replay() {
    Follower follower;
    const Observation right{80,100,5}, center{50,100,5}, near{50,100,30};
    const Observation clipped{10,100,5,true};
    const std::vector<std::optional<Observation>> frames{
        right,right,std::nullopt,right,right,center,center,clipped,near};
    std::vector<std::string> trace;
    for (const auto& frame : frames) trace.push_back(follower.update(frame).action);
    return trace;
}
int main() {
    try {
        for (const auto& trace : {simulate(85), simulate(15), replay()}) {
            for (std::size_t i = 0; i < trace.size(); ++i) {
                if (i) std::cout << ',';
                std::cout << trace[i];
            }
            std::cout << '\n';
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
