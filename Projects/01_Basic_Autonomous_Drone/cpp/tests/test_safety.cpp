#include "dronevision/safety.hpp"
#include <iostream>
#include <limits>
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
    const double nan=std::numeric_limits<double>::quiet_NaN();
    const double inf=std::numeric_limits<double>::infinity();
    for (double observed:{-1.,0.,0.5,2.001,nan,inf}) {
        Supervisor t;
        t.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        st=healthy(2,2); st.flight_observed_at=observed;
        d=t.update(2,st);
        require(d.state=="TAKING_OFF" && d.action=="WAIT" && d.rc.forward==0);
        require(t.update(2.25,healthy(2.25,3)).state=="ACTIVE");
    }
    for (double observed:{-1.,1.,1.5,2.999,4.001,nan,inf}) {
        Supervisor t;
        t.update(1,healthy(1,1,"GROUND"),{"TAKEOFF",{}});
        t.update(2,healthy(2,2));
        st=healthy(4,3); st.flight_observed_at=observed;
        d=t.update(4,st,{"MOVE",{0,10,0,0}});
        require(d.state=="LANDING" && d.action=="LAND" && d.reason=="flight_state_uncertain"
                && d.rc.forward==0 && d.rc.lateral==0 && d.rc.vertical==0 && d.rc.yaw==0);
        require(t.update(4.25,healthy(4.25,4),{"MOVE",{0,10,0,0}}).action=="WAIT");
    }
    {
        Supervisor t;
        t.update(1,healthy(1,1,"GROUND"),{"TAKEOFF",{}});
        t.update(2,healthy(2,2));
        st=healthy(3,3); st.flight_observed_at=2;
        d=t.update(3,st,{"MOVE",{0,10,0,0}});
        require(d.state=="ACTIVE" && d.action=="RC" && d.rc.forward==10);
        st=healthy(3.001,4); st.flight_observed_at=2;
        require(t.update(3.001,st,{"MOVE",{0,10,0,0}}).action=="LAND");
    }
    for (double observed:{-1.,1.9,2.,2.1,3.999,5.001,nan,inf}) {
        Supervisor t;
        t.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        t.update(1,healthy(1,2));
        t.update(2,healthy(2,3),{"LAND",{}});
        st=healthy(5,4,"GROUND"); st.flight_observed_at=observed;
        d=t.update(5,st);
        require(d.state=="LANDING" && d.action=="WAIT" && d.rc.forward==0);
        st=healthy(5.5,5,"GROUND"); st.flight_observed_at=4.5;
        require(t.update(5.5,st).state=="LANDED");
    }
    for (double now:{6.999,7.,7.001,20.}) {
        Supervisor t;
        t.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        t.update(1,healthy(1,2));
        t.update(2,healthy(2,3),{"LAND",{}});
        d=t.update(now,healthy(now,4,"GROUND"));
        if (now<7) require(d.state=="LANDED");
        else {
            require(d.state=="FAULT" && d.action=="OPERATOR_REQUIRED"
                    && d.reason=="landing_unconfirmed" && d.rc.forward==0);
            d=t.update(now+1,healthy(now+1,5,"GROUND"),{"TAKEOFF",{}});
            require(d.state=="FAULT" && d.action=="OPERATOR_REQUIRED");
        }
    }
    {
        Supervisor t;
        t.update(1,healthy(1,1,"GROUND"),{"TAKEOFF",{}});
        t.update(1.25,healthy(1.25,2));
        st=healthy(1.5,3); st.flight_observed_at=1;
        require(t.update(1.5,st,{"MOVE",{0,10,0,0}}).action=="LAND");
    }
    for (double now:{4.999,5.,5.001}) {
        Supervisor t;
        t.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        st=healthy(now,2); st.flight_observed_at=4.75;
        d=t.update(now,st);
        require(d.state==(now<5?"ACTIVE":"LANDING") && d.rc.forward==0);
    }
    for (bool confirmed:{false,true}) {
        Supervisor t;
        t.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
        st=healthy(1,2,"UNKNOWN"); st.transport_fault=true;
        d=t.update(1,st);
        require(d.state=="LANDING" && d.action=="LAND");
        st=healthy(2,3); st.transport_fault=true;
        d=t.update(2,st);
        require(d.state=="LANDING" && d.action=="OPERATOR_REQUIRED"
                && d.reason=="transport_fault_await_ground" && d.rc.forward==0);
        st=healthy(confirmed?3:6,4,"GROUND"); st.transport_fault=true;
        d=t.update(confirmed?3:6,st);
        require(d.state==(confirmed?"LANDED":"FAULT"));
        require(d.action==(confirmed?"WAIT":"OPERATOR_REQUIRED"));
    }
    std::cout << "Safety checks passed\n";
}

