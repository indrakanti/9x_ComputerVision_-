#pragma once
#include "dronevision/capstone.hpp"
#include "dronevision/pid.hpp"
namespace dronevision {
struct Profile {
    int target_kind=0,h_min=22,h_max=45,sat_min=120,val_min=100,marker_id=7,finish_id=42;
    int min_area=5,desired_area=80,max_area=160,deadband=100,kp=24,ki=2,kd=1,forward=12;
    int loss_ms=2500,run_seconds=115;
    void validate() const;
};
Profile load_profile(const std::string& path);
struct LeaderSample {
    std::int64_t sequence;
    double capture,x=0,y=0,area=0;
    bool target=false,finish=false,hazard=false;
};
class LeaderController {
public:
    explicit LeaderController(Profile p);
    Tick tick(double now,const Status& s,const std::optional<LeaderSample>& sample={},bool start=false);
private:
    void reset_tracking();
    Profile p_;
    Supervisor supervisor_;
    FrameGate gate_;
    PID pid_;
    std::string state_="DISARMED",phase_="IDLE";
    int confirm_=0,end_count_=0;
    std::optional<double> loss_at_,previous_at_;
};
}
