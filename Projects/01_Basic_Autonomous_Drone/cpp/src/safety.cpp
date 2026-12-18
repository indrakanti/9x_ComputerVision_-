#include "dronevision/safety.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace dronevision {
RC RC::bounded(int limit) const {
    for (int x:{lateral,forward,vertical,yaw})
        if (x< -100 || x>100) throw std::invalid_argument("Invalid RC input");
    if (limit<1 || limit>100) throw std::invalid_argument("Invalid RC limit");
    return {std::clamp(lateral,-limit,limit),std::clamp(forward,-limit,limit),
            std::clamp(vertical,-limit,limit),std::clamp(yaw,-limit,limit)};
}
Request mission_request(const Decision& d) {
    if (d.state=="COMPLETE" || d.state=="ABORTED") return {"LAND",{}};
    if (d.state=="TRACK") {
        if (d.action=="LEFT") return {"MOVE",{-10,0,0,0}};
        if (d.action=="RIGHT") return {"MOVE",{10,0,0,0}};
        if (d.action=="APPROACH") return {"MOVE",{0,10,0,0}};
    }
    return {};
}
Supervisor::Supervisor(Limits limits):limits_(limits),gate_(limits.frame_age) {
    if (limits_.land_battery<0 || limits_.land_battery>=limits_.takeoff_battery ||
        limits_.takeoff_battery>100 || limits_.max_rc<1 || limits_.max_rc>100)
        throw std::invalid_argument("Invalid safety limits");
    for (double x:{limits_.telemetry_age,limits_.frame_age,limits_.frame_loss,
                  limits_.transition_timeout,limits_.flight_timeout})
        if (!std::isfinite(x) || x<=0) throw std::invalid_argument("Invalid time limits");
}
SafetyDecision Supervisor::emit(const std::string& action,const std::string& reason,RC rc) const {
    return {state_,action,reason,rc};
}
SafetyDecision Supervisor::fault(const std::string& reason) {
    state_="FAULT"; reason_=reason;
    return emit("OPERATOR_REQUIRED",reason_);
}
double Supervisor::observed(const Status& s) {
    return s.flight_observed_at.value_or(s.telemetry_at);
}
bool Supervisor::fresh(double timestamp,double now) const {
    return std::isfinite(timestamp) && timestamp>=0 && now>=timestamp &&
           now<=timestamp+limits_.telemetry_age;
}
SafetyDecision Supervisor::landing(double now,const Status& s,bool link,bool telemetry) {
    // The exclusive deadline applies to the decision time, not the packet time.
    if (now-transition_at_>=limits_.transition_timeout) return fault("landing_unconfirmed");
    if (land_sent_ && telemetry && s.flight=="GROUND" &&
        observed(s)>land_command_at_ && fresh(observed(s),now)) {
        state_="LANDED";
        return emit("WAIT","ground_confirmed");
    }
    if (!link || !s.landing_ok) return emit("OPERATOR_REQUIRED","landing_link_or_area_unavailable");
    if (!land_sent_) {
        land_sent_=true; land_command_at_=now;
        return emit("LAND",reason_);
    }
    // A failed response is not ground evidence; alert and keep monitoring.
    if (s.transport_fault) return emit("OPERATOR_REQUIRED","transport_fault_await_ground");
    return emit("WAIT","await_ground");
}
SafetyDecision Supervisor::begin_landing(double now,const Status& s,bool link,bool telemetry,
                                       const std::string& reason) {
    state_="LANDING"; reason_=reason; transition_at_=now; land_sent_=false;
    return landing(now,s,link,telemetry);
}
SafetyDecision Supervisor::update(double now,const Status& s,const Request& request) {
    if (state_=="FAULT") return emit("OPERATOR_REQUIRED",reason_);
    if (state_=="LANDED") return emit("WAIT","ground_confirmed");
    if (!std::isfinite(now) || now<0 || now<last_now_) return fault("clock_invalid");
    last_now_=now;
    const bool link=fresh(s.link_at,now);
    const bool telemetry=fresh(s.telemetry_at,now) && s.battery>=0 && s.battery<=100 &&
        (s.flight=="GROUND" || s.flight=="AIRBORNE" || s.flight=="UNKNOWN");
    const double observed_at=observed(s);
    const bool flight_fresh=fresh(observed_at,now);
    const bool frame=gate_.accept(s.frame_sequence,s.frame_at,now);
    if (state_=="LANDING") return landing(now,s,link,telemetry);
    if (state_=="DISARMED") {
        if (telemetry && s.flight=="AIRBORNE")
            return begin_landing(now,s,link,telemetry,"unexpected_airborne");
        if (request.action!="TAKEOFF") return emit("WAIT","disarmed");
        if (!(link && telemetry && frame && s.flight=="GROUND" &&
              flight_fresh && s.battery>=limits_.takeoff_battery && s.operator_ok && s.clearance_ok && s.landing_ok &&
              !s.abort && !s.transport_fault)) return emit("WAIT","preflight_rejected");
        state_="TAKING_OFF"; transition_at_=flight_at_=now;
        return emit("TAKEOFF","preflight_passed");
    }
    std::string reason;
    if (s.abort || request.action=="ABORT" || request.action=="LAND") reason="requested_landing";
    else if (s.transport_fault) reason="transport_fault";
    else if (!link) reason="link_stale";
    else if (!telemetry) reason="telemetry_invalid";
    else if (s.battery<=limits_.land_battery) reason="low_battery";
    else if (!s.operator_ok || !s.clearance_ok || !s.landing_ok) reason="supervision_or_clearance_lost";
    else if (now-flight_at_>=limits_.flight_timeout) reason="flight_timeout";
    if (!reason.empty()) return begin_landing(now,s,link,telemetry,reason);
    if (state_=="TAKING_OFF") {
        if (now-transition_at_>=limits_.transition_timeout)
            return begin_landing(now,s,link,telemetry,"takeoff_unconfirmed");
        if (s.flight=="AIRBORNE" && flight_fresh && observed_at>transition_at_) {
            state_="ACTIVE";
            return emit("HOLD","airborne_confirmed");
        }
        return emit("WAIT","await_airborne");
    }
    if (s.flight!="AIRBORNE" || !flight_fresh || observed_at<=flight_at_)
        return begin_landing(now,s,link,telemetry,"flight_state_uncertain");
    if (!frame) {
        if (!loss_at_) loss_at_=now;
        if (now-*loss_at_>=limits_.frame_loss) return begin_landing(now,s,link,telemetry,"frame_timeout");
        return emit("HOLD","frame_invalid");
    }
    loss_at_.reset();
    if (request.action=="HOLD") return emit("HOLD","mission_hold");
    if (request.action!="MOVE") return emit("HOLD","intent_invalid");
    try { return emit("RC","bounded_motion",request.rc.bounded(limits_.max_rc)); }
    catch (const std::invalid_argument&) { return emit("HOLD","rc_invalid"); }
}
}

