#pragma once
#include "dronevision/safety.hpp"
namespace dronevision {
struct Tick { Decision mission; SafetyDecision safety; };
std::string command_for(const SafetyDecision& decision);
class Controller {
public:
    explicit Controller(std::vector<Waypoint> route,Limits limits={});
    std::optional<Waypoint> expected() const { return mission_.expected(); }
    Tick tick(double now,const Status& status,const std::optional<Sample>& sample=std::nullopt,
              bool start=false);
private:
    Mission mission_;
    Supervisor supervisor_;
    std::string state_="DISARMED";
    Decision decision_{"IDLE",0,"HOLD",""};
};
}
