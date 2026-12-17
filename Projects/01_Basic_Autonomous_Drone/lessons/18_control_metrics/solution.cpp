#include "dronevision/pid.hpp"
#include <algorithm>
#include <cmath>
#include <iostream>

static void evaluate(const char* name, dronevision::Gains gains) {
    dronevision::PID pid(gains);
    double error=0.7, velocity=0, squared=0, minimum=0, final_error=0;
    for (int i=0;i<160;++i) {
        final_error=error;
        minimum=std::min(minimum,error);
        squared+=error*error;
        const double command=pid.step(error,0.1);
        velocity+=0.25*(command/20-velocity);
        error-=0.1*(velocity-0.05);
    }
    std::cout << name << ' ' << std::sqrt(squared/160) << ' '
              << std::abs(final_error) << ' ' << -minimum << '\n';
}
int main() {
    evaluate("P",{30,0,0});
    evaluate("PID",{});
}
