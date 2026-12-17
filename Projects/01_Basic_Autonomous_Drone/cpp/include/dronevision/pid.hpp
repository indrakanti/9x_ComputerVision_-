#pragma once
#include "dronevision/follow.hpp"

namespace dronevision {
struct Gains {
    double kp=30, ki=5, kd=4, limit=20, integral_limit=2;
};
class PID {
public:
    explicit PID(Gains gains = {});
    void reset();
    double step(double error, double dt);
    double integral() const { return integral_; }
private:
    Gains g_;
    double integral_=0;
    std::optional<double> previous_;
};
class SmoothFollower {
public:
    explicit SmoothFollower(Gains gains = {});
    void reset();
    Advice update(const std::optional<Observation>& obs, double dt);
private:
    PID pid_;
    bool confirmed_=false;
    double lateral_=0;
};
}
