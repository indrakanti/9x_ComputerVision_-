#include "dronevision/mission.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <sstream>
#include <stdexcept>
#include <utility>

namespace dronevision {
static void validate_route(const std::vector<Waypoint>& route) {
    if (route.empty() || route.size()>32) throw std::invalid_argument("Invalid route size");
    for (std::size_t i=0;i<route.size();++i) {
        const auto& w=route[i];
        if (!((w.kind=="marker" && w.marker_id>=0 && w.marker_id<50) ||
              (w.kind=="yellow" && w.marker_id==-1)))
            throw std::invalid_argument("Invalid landmark");
        for (std::size_t j=0;j<i;++j)
            if (route[j]==w) throw std::invalid_argument("Duplicate landmark");
    }
}
std::vector<Waypoint> load_route(const std::string& path) {
    std::ifstream file(path);
    if (!file) throw std::invalid_argument("Cannot open route");
    std::vector<Waypoint> route;
    std::string line;
    while (std::getline(file,line)) {
        const auto comment=line.find('#');
        if (comment!=std::string::npos) line.resize(comment);
        std::istringstream input(line);
        std::string kind,id,extra;
        if (!(input>>kind)) continue;
        if (kind=="yellow" && !(input>>extra)) route.push_back({"yellow",-1});
        else if (kind=="marker" && (input>>id) && !(input>>extra) &&
                 id.size()<=2 && !id.empty() &&
                 std::all_of(id.begin(),id.end(),[](char c){ return c>='0' && c<='9'; }))
            route.push_back({"marker",std::stoi(id)});
        else throw std::invalid_argument("Invalid route line");
    }
    validate_route(route);
    return route;
}
Mission::Mission(std::vector<Waypoint> route,double mission_timeout,
                 double waypoint_timeout,double recovery_timeout)
    :route_(std::move(route)),mission_timeout_(mission_timeout),
     waypoint_timeout_(waypoint_timeout),recovery_timeout_(recovery_timeout) {
    validate_route(route_);
    for (double t:{mission_timeout_,waypoint_timeout_,recovery_timeout_})
        if (!std::isfinite(t) || t<=0) throw std::invalid_argument("Invalid mission deadlines");
}
std::optional<Waypoint> Mission::expected() const {
    if (index_>=route_.size()) return std::nullopt;
    return route_[index_];
}
Decision Mission::decision(const std::string& action,const std::string& reason) const {
    return {state_,index_,action,reason};
}
Decision Mission::start(double now) {
    if (state_!="IDLE" || !std::isfinite(now) || now<0)
        throw std::invalid_argument("Invalid mission start");
    start_time_=waypoint_time_=last_now_=now;
    state_="ACQUIRE";
    return decision("HOLD","started");
}
Decision Mission::abort(const std::string& reason) {
    state_="ABORTED";
    reason_=reason;
    return decision("HOLD",reason_);
}
Decision Mission::missing(double now,const std::string& reason) {
    confirm_=0;
    if (state_=="TRACK" || state_=="VERIFY") {
        state_="RECOVER";
        recover_time_=now;
    }
    return decision("HOLD",reason);
}
Decision Mission::update(double now,const std::optional<Sample>& sample) {
    if (state_=="COMPLETE") return decision("LAND_REQUEST","route_complete");
    if (state_=="ABORTED") return decision("HOLD",reason_);
    if (state_=="IDLE") return decision("HOLD","not_started");
    if (!std::isfinite(now) || now<last_now_) return abort("clock_invalid");
    last_now_=now;
    if (now-start_time_>=mission_timeout_) return abort("mission_timeout");
    if (now-waypoint_time_>=waypoint_timeout_) return abort("waypoint_timeout");
    if (state_=="RECOVER" && now-recover_time_>=recovery_timeout_)
        return abort("recovery_timeout");
    if (!sample || !gate_.accept(sample->sequence,sample->capture,now))
        return missing(now,"frame_invalid");
    if (sample->hazard=="STOP_RED" || sample->hazard=="STOP_EXPANSION") return abort("hazard");
    if (sample->hazard!="OBSERVE") return missing(now,"perception_unavailable");
    const auto& e=sample->evidence;
    if (!e || !expected() || e->landmark!=*expected() ||
        (e->action!="LEFT" && e->action!="RIGHT" && e->action!="APPROACH" &&
         e->action!="ARRIVED")) return missing(now,"target_invalid");
    if (state_=="ACQUIRE" || state_=="RECOVER") {
        ++confirm_;
        if (confirm_>=2) {
            state_="TRACK"; confirm_=0;
            return decision("HOLD","acquired");
        }
        return decision("HOLD","confirm_acquire");
    }
    if (e->action=="ARRIVED") {
        state_="VERIFY";
        ++confirm_;
        if (confirm_<2) return decision("HOLD","confirm_arrival");
        ++index_; confirm_=0;
        if (!expected()) {
            state_="COMPLETE";
            return decision("LAND_REQUEST","route_complete");
        }
        state_="ACQUIRE"; waypoint_time_=now;
        return decision("HOLD","waypoint_complete");
    }
    state_="TRACK"; confirm_=0;
    return decision(e->action,"tracking");
}
}
