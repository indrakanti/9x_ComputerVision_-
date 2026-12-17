#include "dronevision/capstone.hpp"
#include <cmath>
#include <utility>
namespace dronevision {
std::string command_for(const SafetyDecision& d) {
    if (d.action=="TAKEOFF" && d.state=="TAKING_OFF") return "takeoff";
    if (d.action=="LAND" && d.state=="LANDING") return "land";
    if (d.state=="ACTIVE" && d.action=="HOLD") return "rc 0 0 0 0";
    if (d.state=="ACTIVE" && d.action=="RC") {
        const auto r=d.rc.bounded(100);
        return "rc "+std::to_string(r.lateral)+" "+std::to_string(r.forward)+" "+
            std::to_string(r.vertical)+" "+std::to_string(r.yaw);
    }
    return "";
}
Controller::Controller(std::vector<Waypoint> route,Limits limits)
    :mission_(std::move(route)),supervisor_(limits) {}
Tick Controller::tick(double now,const Status& status,const std::optional<Sample>& sample,bool start) {
    Request request;
    if (state_=="DISARMED" && start) request={"TAKEOFF",{}};
    if (state_=="ACTIVE" && std::isfinite(now) && now>=0) {
        if (decision_.state=="IDLE") decision_=mission_.start(now);
        const auto matched=sample && sample->sequence==status.frame_sequence &&
            sample->capture==status.frame_at;
        decision_=mission_.update(now,matched?sample:std::nullopt);
        request=mission_request(decision_);
    }
    const auto decision=supervisor_.update(now,status,request);
    state_=decision.state;
    return {decision_,decision};
}
}
