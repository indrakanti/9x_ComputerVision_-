#include "dronevision/mission.hpp"
#include <iostream>
#include <stdexcept>
using namespace dronevision;
static void require(bool ok) {
    if (!ok) throw std::runtime_error("Mission assertion failed");
}
int main() {
    try {
        const Waypoint marker{"marker",7};
        const Evidence arrived{marker,"ARRIVED"};
        Mission m({marker});
        require(m.update(0).state=="IDLE");
        require(m.start(0).state=="ACQUIRE");
        for (int i=1;i<=3;++i)
            require(m.update(i/10.0+0.01,Sample{i,i/10.0,"OBSERVE",arrived}).waypoint==0);
        require(m.update(0.32,Sample{3,0.3,"OBSERVE",arrived}).state=="RECOVER");
        for (int i=4;i<=6;++i)
            require(m.update(i/10.0+0.01,Sample{i,i/10.0,"OBSERVE",arrived}).waypoint==0);
        require(m.update(0.71,Sample{7,0.7,"OBSERVE",arrived}).action=="LAND_REQUEST");
        require(m.update(1).state=="COMPLETE");
        Mission timeout({marker},90,1);
        timeout.start(0);
        require(timeout.update(1).reason=="waypoint_timeout");
        Mission hazard({marker});
        hazard.start(0);
        require(hazard.update(0.1,Sample{1,0.09,"STOP_RED",std::nullopt}).state=="ABORTED");
        require(hazard.update(0.2,Sample{2,0.19,"OBSERVE",arrived}).state=="ABORTED");
        Mission clock({marker});
        clock.start(1);
        require(clock.update(0.5).reason=="clock_invalid");
        bool rejected=false;
        try { Mission invalid({marker,marker}); } catch (const std::invalid_argument&) {
            rejected=true;
        }
        require(rejected);
        std::cout<<"Mission tests passed\n"; return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
