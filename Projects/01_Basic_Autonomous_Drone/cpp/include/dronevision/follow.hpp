#pragma once
#include <optional>
#include <string>

namespace dronevision {
struct Observation {
    double x;
    int width;
    double coverage;
    bool clipped = false;
};
struct Advice {
    std::string action = "HOLD";
    int lateral = 0;
    int forward = 0;
};
double normalized_error(double x, int width);
std::string bin_for(double x, int width);
class Follower {
public:
    explicit Follower(double stop_percent = 30.0, int confirmations = 2);
    void reset();
    Advice update(const std::optional<Observation>& obs);
private:
    double stop_percent_;
    int confirmations_;
    std::string pending_ = "HOLD";
    int count_ = 0;
};
}
