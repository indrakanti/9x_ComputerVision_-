#pragma once
#include "dronevision/frame_health.hpp"
#include <optional>
#include <string>
#include <vector>

namespace dronevision {
struct Waypoint {
    std::string kind;
    int marker_id=-1;
    bool operator==(const Waypoint& other) const {
        return kind==other.kind && marker_id==other.marker_id;
    }
    bool operator!=(const Waypoint& other) const { return !(*this==other); }
};
std::vector<Waypoint> load_route(const std::string& path);
struct Evidence {
    Waypoint landmark;
    std::string action;
};
struct Sample {
    std::int64_t sequence;
    double capture;
    std::string hazard;
    std::optional<Evidence> evidence;
};
struct Decision {
    std::string state;
    std::size_t waypoint;
    std::string action="HOLD",reason;
};
class Mission {
public:
    explicit Mission(std::vector<Waypoint> route,double mission_timeout=90,
                     double waypoint_timeout=20,double recovery_timeout=3);
    std::optional<Waypoint> expected() const;
    Decision start(double now);
    Decision update(double now,const std::optional<Sample>& sample=std::nullopt);
private:
    Decision decision(const std::string& action="HOLD",const std::string& reason="") const;
    Decision abort(const std::string& reason);
    Decision missing(double now,const std::string& reason);
    std::vector<Waypoint> route_;
    double mission_timeout_,waypoint_timeout_,recovery_timeout_;
    FrameGate gate_;
    std::string state_="IDLE",reason_;
    std::size_t index_=0;
    int confirm_=0;
    double start_time_=0,waypoint_time_=0,last_now_=0,recover_time_=0;
};
}
