#include "dronevision/leader.hpp"
#include <algorithm>
#include <cmath>
#include <fstream>
#include <map>
#include <sstream>
#include <stdexcept>
namespace dronevision {
void Profile::validate() const {
    if (!(target_kind>=0 && target_kind<=1 && h_min>=0 && h_min<=179 && h_max>=0 && h_max<=179 &&
          sat_min>=1 && sat_min<=255 && val_min>=1 && val_min<=255 &&
          marker_id>=0 && marker_id<50 && finish_id>=0 && finish_id<50 && marker_id!=finish_id &&
          min_area>=1 && min_area<desired_area && desired_area<max_area && max_area<=500 &&
          deadband>=20 && deadband<=300 && kp>=0 && kp<=50 && ki>=0 && ki<=10 && kd>=0 && kd<=10 &&
          forward>=1 && forward<=20 && loss_ms>=500 && loss_ms<=5000 &&
          run_seconds>=10 && run_seconds<=115)) throw std::invalid_argument("Profile out of training bounds");
}
Profile load_profile(const std::string& path) {
    std::ifstream file(path);
    if (!file) throw std::runtime_error("Cannot read profile");
    Profile p;
    std::map<std::string,int*> keys{
        {"target_kind",&p.target_kind},{"h_min",&p.h_min},{"h_max",&p.h_max},
        {"sat_min",&p.sat_min},{"val_min",&p.val_min},{"marker_id",&p.marker_id},
        {"finish_id",&p.finish_id},{"min_area",&p.min_area},{"desired_area",&p.desired_area},
        {"max_area",&p.max_area},{"deadband",&p.deadband},{"kp",&p.kp},{"ki",&p.ki},
        {"kd",&p.kd},{"forward",&p.forward},{"loss_ms",&p.loss_ms},{"run_seconds",&p.run_seconds}};
    std::string line,key,value,extra;
    while (std::getline(file,line)) {
        std::istringstream in(line.substr(0,line.find('#')));
        if (!(in>>key)) continue;
        if (!(in>>value) || in>>extra || value.size()>4 ||
            !std::all_of(value.begin(),value.end(),[](char c){return c>='0' && c<='9';}))
            throw std::invalid_argument("Invalid profile line");
        const auto it=keys.find(key);
        if (it==keys.end()) throw std::invalid_argument("Invalid or duplicate key");
        *it->second=std::stoi(value);
        keys.erase(it);
    }
    if (!keys.empty()) throw std::invalid_argument("Missing profile key");
    p.validate(); return p;
}
static Limits limits(Profile p) {
    p.validate(); Limits l; l.flight_timeout=p.run_seconds; return l;
}
LeaderController::LeaderController(Profile p):p_(p),supervisor_(limits(p)),
    pid_({static_cast<double>(p.kp),static_cast<double>(p.ki),static_cast<double>(p.kd),20,1}) {}
void LeaderController::reset_tracking() { confirm_=0; previous_at_.reset(); pid_.reset(); }
Tick LeaderController::tick(double now,const Status& s,const std::optional<LeaderSample>& a,bool start) {
    const auto& p=p_;
    const bool fresh=a && a->sequence==s.frame_sequence && a->capture==s.frame_at &&
        gate_.accept(a->sequence,a->capture,now);
    const bool valid=fresh && a->target && std::isfinite(a->x) && std::isfinite(a->y) &&
        std::isfinite(a->area) && std::abs(a->x)<=1 && std::abs(a->y)<=1 &&
        a->area>=p.min_area/1000.0 && a->area<=1;
    Request r; std::string reason="idle";
    if (state_=="DISARMED" && start && valid && !a->hazard) r.action="TAKEOFF";
    else if (state_=="ACTIVE") {
        if (fresh && a->hazard) { phase_="ABORTED"; reason="expansion_warning"; r.action="LAND"; }
        else if (fresh && a->finish) {
            reset_tracking(); ++end_count_; phase_="FINISH_VERIFY"; reason="visual_finish";
            if (end_count_>=3) { phase_="FINISH_REQUESTED"; r.action="LAND"; }
        } else {
            end_count_=0;
            if (!valid) {
                reset_tracking(); if (!loss_at_) loss_at_=now;
                phase_="LOST"; reason="target_missing";
                if (now-*loss_at_>=p.loss_ms/1000.0) {
                    phase_="ABORTED"; reason="target_timeout"; r.action="LAND";
                }
            } else {
                loss_at_.reset(); ++confirm_; phase_="ACQUIRE"; reason="confirm_target";
                const double dt=previous_at_?a->capture-*previous_at_:0.1;
                previous_at_=a->capture;
                if (!(dt>=0.01 && dt<=0.25)) reset_tracking();
                else if (confirm_>=2) {
                    phase_="FOLLOW"; reason="tracking";
                    if (a->area>=p.max_area/1000.0 || std::abs(a->y)>0.3) {
                        pid_.reset(); reason="too_close_or_vertical_offset";
                    } else if (std::abs(a->x)>p.deadband/1000.0) {
                        r.action="MOVE"; r.rc.yaw=static_cast<int>(std::round(pid_.step(a->x,dt)));
                    } else {
                        pid_.reset();
                        if (a->area<p.desired_area/1000.0) {
                            const double desired=p.desired_area/1000.0;
                            r.action="MOVE"; r.rc.forward=std::max(1,static_cast<int>(
                                std::round(p.forward*(desired-a->area)/desired)));
                        } else reason="range_band";
                    }
                }
            }
        }
    }
    const auto d=supervisor_.update(now,s,r); state_=d.state;
    return {{phase_,0,r.action,reason},d};
}
}
