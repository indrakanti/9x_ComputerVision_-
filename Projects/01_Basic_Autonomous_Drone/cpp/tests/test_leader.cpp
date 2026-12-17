#include "dronevision/leader.hpp"
#include <stdexcept>
using namespace dronevision;
static void require(bool v) { if (!v) throw std::runtime_error("Leader check failed"); }
int main(int argc,char** argv) {
    if (argc!=2) return 2;
    const auto p=load_profile(argv[1]);
    LeaderController c(p);
    for (int i=0;i<=10;++i) {
        const double t=i/10.0;
        Status s{80,t,t,i==0?"GROUND":"AIRBORNE",i,t,true,true,true,false,false,t};
        LeaderSample a{i,t,i==4?0.5:0,0,0.02,i!=5 && i<8,i>=8,false};
        const auto d=c.tick(t,s,a,i==0);
        const auto cmd=command_for(d.safety);
        if (i==0) require(cmd=="takeoff");
        if (i==3) require(cmd=="rc 0 9 0 0");
        if (i==4) require(d.safety.rc.yaw>0);
        if (i==5 || i==6 || i==8 || i==9) require(cmd=="rc 0 0 0 0");
        if (i==10) require(cmd=="land");
    }
    Status s{80,1.1,1.1,"GROUND",11,1.1,true,true,true,false,false,1.0};
    require(c.tick(1.1,s).safety.state=="LANDING");
    s.flight_observed_at=1.2; s.telemetry_at=s.link_at=1.2;
    require(c.tick(1.2,s).safety.state=="LANDED");
}
