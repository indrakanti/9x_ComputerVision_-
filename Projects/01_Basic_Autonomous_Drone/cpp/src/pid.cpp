#include "dronevision/pid.hpp"
#include <algorithm>
#include <cmath>
#include <stdexcept>

namespace dronevision {
static bool valid_dt(double dt) {
    return std::isfinite(dt) && dt >= 0.01 && dt <= 0.25;
}
static bool between(double v, double lo, double hi) {
    return std::isfinite(v) && v >= lo && v <= hi;
}
static double clamp(double v, double limit) {
    return std::clamp(v, -limit, limit);
}
PID::PID(Gains gains): g_(gains) {
    if (!between(g_.kp,0,100) || !between(g_.ki,0,100) || !between(g_.kd,0,100) ||
        !between(g_.limit,1,100) || !between(g_.integral_limit,0,10))
        throw std::invalid_argument("Invalid PID gains or limits");
}
void PID::reset() {
    integral_=0;
    previous_.reset();
}
double PID::step(double error, double dt) {
    if (!valid_dt(dt) || !between(error,-1,1)) {
        reset();
        throw std::invalid_argument("Invalid error or sample interval");
    }
    const double derivative=previous_ ? (error-*previous_)/dt : 0;
    const double proposed=clamp(integral_+error*dt,g_.integral_limit);
    const double raw=g_.kp*error+g_.ki*proposed+g_.kd*derivative;
    if (!((raw>g_.limit && error>0) || (raw< -g_.limit && error<0)))
        integral_=proposed;
    previous_=error;
    return clamp(g_.kp*error+g_.ki*integral_+g_.kd*derivative,g_.limit);
}
SmoothFollower::SmoothFollower(Gains gains): pid_(gains) {}
void SmoothFollower::reset() {
    pid_.reset();
    confirmed_=false;
    lateral_=0;
}
Advice SmoothFollower::update(const std::optional<Observation>& obs, double dt) {
    if (!valid_dt(dt) || !obs || obs->clipped || !between(obs->coverage,0,100) ||
        obs->coverage==0 || obs->width<1 || !between(obs->x,0,obs->width-1)) {
        reset();
        return {};
    }
    if (obs->coverage>=30) {
        reset();
        return {"STOP",0,0};
    }
    if (!confirmed_) {
        confirmed_=true;
        return {};
    }
    const double error=normalized_error(obs->x,obs->width);
    double desired=0;
    if (std::abs(error)<=0.08) pid_.reset();
    else desired=pid_.step(error,dt);
    lateral_+=clamp(desired-lateral_,80*dt);
    const int lateral=static_cast<int>(std::round(lateral_));
    if (lateral) return {lateral>0 ? "RIGHT" : "LEFT",lateral,0};
    if (std::abs(error)<=0.08 && lateral_==0) return {"FORWARD",0,10};
    return {};
}
}
