#include "dronevision/safety.hpp"
#include <iostream>
#include <stdexcept>
using namespace dronevision;
void require(bool value) {
    if (!value) throw std::runtime_error("Safety acceptance failed");
}
Status healthy(double t,std::int64_t seq,const std::string& flight="AIRBORNE") {
    return {80,t,t,flight,seq,t,true,true,true,false,false};
}
int main() {
    Supervisor s;
    auto st=healthy(0,1,"GROUND"); st.operator_ok=false;
    require(s.update(0,st,{"TAKEOFF",{}}).action=="WAIT");
    require(s.update(1,healthy(1,2,"GROUND"),{"TAKEOFF",{}}).action=="TAKEOFF");
    auto old=healthy(2,3); old.telemetry_at=1;
    require(s.update(2,old).state=="TAKING_OFF");
    require(s.update(3,healthy(3,4)).state=="ACTIVE");
    auto d=s.update(4,healthy(4,5),{"MOVE",{-100,100,0,50}});
    require(d.action=="RC" && d.rc.lateral==-20 && d.rc.forward==20 && d.rc.yaw==20);
    require(s.update(5,healthy(5,5)).action=="HOLD");
    require(s.update(6,healthy(6,5)).reason=="frame_timeout");
    st=healthy(7,6,"GROUND"); st.telemetry_at=6;
    require(s.update(7,st).state=="LANDING");
    require(s.update(8,healthy(8,7,"GROUND")).state=="LANDED");
    require(s.update(9,healthy(9,8,"GROUND"),{"TAKEOFF",{}}).action=="WAIT");
    Supervisor f;
    f.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
    f.update(1,healthy(1,2));
    st=healthy(2,3); st.link_at=0;
    require(f.update(2,st).action=="OPERATOR_REQUIRED");
    require(f.update(3,healthy(3,4)).action=="LAND");
    require(f.update(4,healthy(4,5)).action=="WAIT");
    require(f.update(7,healthy(7,6)).state=="FAULT");
    require(f.update(8,healthy(8,7,"GROUND")).state=="FAULT");
    require(mission_request({"TRACK",0,"LEFT",""}).rc.lateral==-10);
    require(mission_request({"COMPLETE",1,"HOLD",""}).action=="LAND");
    std::cout << "Safety checks passed\n";
}
