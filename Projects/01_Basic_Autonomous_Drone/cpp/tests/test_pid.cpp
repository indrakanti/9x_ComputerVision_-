#include "dronevision/pid.hpp"
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

using namespace dronevision;
static void require(bool ok) {
    if (!ok) throw std::runtime_error("PID assertion failed");
}
static bool close(double a,double b) { return std::abs(a-b)<1e-9; }
int main() {
    try {
        PID p({10,2,1,100});
        require(close(p.step(0.5,0.1),5.1));
        require(close(p.step(0.4,0.1),3.18));
        p.reset();
        require(close(p.step(0.4,0.1),4.08));
        PID saturated({100,10,0});
        for (int i=0;i<50;++i) require(saturated.step(1,0.1)==20);
        require(saturated.integral()==0);
        for (double dt : {0.0,-1.0,0.3,std::numeric_limits<double>::quiet_NaN()}) {
            bool rejected=false;
            try { saturated.step(1,dt); } catch (const std::invalid_argument&) {
                rejected=true;
            }
            require(rejected);
        }
        SmoothFollower f;
        const Observation right{80,100,5}, center{49.5,100,10};
        require(f.update(right,0.1).action=="HOLD");
        require(f.update(right,0.1).lateral==8);
        require(f.update(std::nullopt,0.1).action=="HOLD");
        require(f.update(right,0.1).action=="HOLD");
        require(f.update(right,0.3).action=="HOLD");
        require(f.update(Observation{49.5,100,30},0.1).action=="STOP");
        require(f.update(Observation{10,100,5,true},0.1).action=="HOLD");
        require(f.update(center,0.1).action=="HOLD");
        require(f.update(center,0.1).forward==10);
        std::cout << "PID tests passed\n";
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
