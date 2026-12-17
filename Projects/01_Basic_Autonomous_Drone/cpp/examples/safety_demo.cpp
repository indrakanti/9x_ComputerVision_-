#include "dronevision/safety.hpp"
#include <iostream>
using namespace dronevision;

Status healthy(double t,std::int64_t seq,const std::string& flight="AIRBORNE") {
    return {80,t,t,flight,seq,t,true,true,true,false,false};
}
void show(const char* name,const SafetyDecision& d) {
    const auto& r=d.rc;
    std::cout << name << ',' << d.state << ',' << d.action << ',' << d.reason << ','
              << r.lateral << ',' << r.forward << ',' << r.vertical << ',' << r.yaw << '\n';
}
int main() {
    Supervisor sup;
    auto s=healthy(0,1,"GROUND"); s.battery=39;
    show("low_preflight",sup.update(0,s,{"TAKEOFF",{}}));
    show("takeoff",sup.update(1,healthy(1,2,"GROUND"),{"TAKEOFF",{}}));
    s=healthy(2,3); s.telemetry_at=1;
    show("await_airborne",sup.update(2,s));
    show("airborne",sup.update(3,healthy(3,4)));
    show("clamp",sup.update(4,healthy(4,5),{"MOVE",{-90,100,0,50}}));
    show("invalid_rc",sup.update(5,healthy(5,6),{"MOVE",{101,0,0,0}}));
    show("land",sup.update(6,healthy(6,7),{"LAND",{}}));
    s=healthy(7,8,"GROUND"); s.telemetry_at=6;
    show("old_ground",sup.update(7,s));
    show("ground",sup.update(8,healthy(8,9,"GROUND")));
    show("no_rearm",sup.update(9,healthy(9,10,"GROUND"),{"TAKEOFF",{}}));
    for (const std::string scenario:{"link","frame","battery","landing_area","transport","timeout","clock"}) {
        Supervisor a;
        a.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        a.update(1,healthy(1,2));
        if (scenario=="link") {
            s=healthy(2,3); s.link_at=0;
            show("link_lost",a.update(2,s));
            show("link_return",a.update(3,healthy(3,4)));
            show("link_wait",a.update(4,healthy(4,5)));
        } else if (scenario=="frame") {
            show("frame_hold",a.update(2,healthy(2,2),{"MOVE",{0,20,0,0}}));
            show("frame_land",a.update(3,healthy(3,2)));
        } else if (scenario=="battery") {
            s=healthy(2,3); s.battery=25;
            show("battery_land",a.update(2,s));
        } else if (scenario=="landing_area") {
            s=healthy(2,3); s.landing_ok=false;
            show("area_lost",a.update(2,s));
        } else if (scenario=="transport") {
            a.update(2,healthy(2,3),{"LAND",{}});
            s=healthy(3,4); s.transport_fault=true;
            show("transport_fault",a.update(3,s));
        } else if (scenario=="timeout") {
            a.update(2,healthy(2,3),{"LAND",{}});
            show("land_timeout",a.update(7,healthy(7,4)));
        } else {
            show("clock_fault",a.update(0,healthy(0,3)));
        }
    }
}
