#include "dronevision/capstone.hpp"
#include <stdexcept>
using namespace dronevision;
static void require(bool v) { if (!v) throw std::runtime_error("Capstone check failed"); }
static Status status(double t,std::int64_t n,const std::string& f="AIRBORNE") {
    return {80,t,t,f,n,t,true,true,true,false,false,t};
}
int main() {
    const Waypoint yellow{"yellow",-1};
    Controller c({yellow});
    require(command_for(c.tick(0,status(0,0,"GROUND"),{},true).safety)=="takeoff");
    auto st=status(0.1,1); st.flight_observed_at=0;
    require(c.tick(0.1,st).safety.state=="TAKING_OFF");
    require(command_for(c.tick(0.2,status(0.2,2)).safety)=="rc 0 0 0 0");
    require(c.tick(0.3,status(0.3,3),Sample{3,0.3,"OBSERVE",Evidence{yellow,"APPROACH"}})
            .mission.state=="ACQUIRE");
    require(c.tick(0.4,status(0.4,4),Sample{4,0.4,"OBSERVE",Evidence{yellow,"APPROACH"}})
            .mission.state=="TRACK");
    require(command_for(c.tick(0.5,status(0.5,5),
            Sample{5,0.5,"OBSERVE",Evidence{yellow,"APPROACH"}}).safety)=="rc 0 10 0 0");
    require(command_for(c.tick(0.6,status(0.6,6),
            Sample{10,0.6,"OBSERVE",Evidence{yellow,"APPROACH"}}).safety)=="rc 0 0 0 0");
    const auto t=c.tick(0.7,status(0.7,7),Sample{7,0.7,"STOP_RED",{}});
    require(t.mission.state=="ABORTED" && command_for(t.safety)=="land");
    st=status(0.8,8,"GROUND"); st.flight_observed_at=0.6;
    require(c.tick(0.8,st).safety.state=="LANDING");
    require(c.tick(0.9,status(0.9,9,"GROUND")).safety.state=="LANDED");
}
