#pragma once
#include "dronevision/frame_health.hpp"
#include "dronevision/mission.hpp"
#include <optional>
#include <string>

namespace dronevision {
struct Limits {
    int takeoff_battery=40,land_battery=25;
    double telemetry_age=1,frame_age=0.25,frame_loss=1,transition_timeout=5,flight_timeout=120;
    int max_rc=20;
};
struct RC {
    int lateral=0,forward=0,vertical=0,yaw=0;
    RC bounded(int limit) const;
};
struct Request {
    std::string action="HOLD";
    RC rc{};
};
struct Status {
    int battery;
    double telemetry_at,link_at;
    std::string flight;
    std::int64_t frame_sequence;
    double frame_at;
    bool operator_ok=false,clearance_ok=false,landing_ok=false,abort=false,transport_fault=false;
    // nullopt asserts synchronous observation at telemetry_at (offline samples).
    // Hardware adapters must supply the independent timestamp, or -1 if unknown.
    std::optional<double> flight_observed_at=std::nullopt;
};
struct SafetyDecision {
    std::string state,action,reason;
    RC rc{};
};
Request mission_request(const Decision& decision);
class Supervisor {
public:
    explicit Supervisor(Limits limits={});
    SafetyDecision update(double now,const Status& status,const Request& request={});
private:
    SafetyDecision emit(const std::string& action,const std::string& reason,RC rc={}) const;
    SafetyDecision fault(const std::string& reason);
    static double observed(const Status& status);
    bool fresh(double timestamp,double now) const;
    SafetyDecision landing(double now,const Status& status,bool link,bool telemetry);
    SafetyDecision begin_landing(double now,const Status& status,bool link,bool telemetry,
                                 const std::string& reason);
    Limits limits_;
    FrameGate gate_;
    std::string state_="DISARMED",reason_;
    double last_now_=-1,transition_at_=0,flight_at_=0,land_command_at_=-1;
    std::optional<double> loss_at_;
    bool land_sent_=false;
};
}

