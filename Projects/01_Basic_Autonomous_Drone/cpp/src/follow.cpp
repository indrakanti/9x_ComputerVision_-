#include "dronevision/follow.hpp"
#include <cmath>
#include <stdexcept>

namespace dronevision {
static bool valid_x(double x, int width) {
    return width >= 1 && std::isfinite(x) && x >= 0 && x <= width - 1;
}
double normalized_error(double x, int width) {
    if (!valid_x(x, width)) throw std::invalid_argument("Invalid image coordinate");
    return 2 * (x + 0.5) / width - 1;
}
std::string bin_for(double x, int width) {
    if (!valid_x(x, width)) throw std::invalid_argument("Invalid image coordinate");
    if (3 * (x + 0.5) < width) return "LEFT";
    if (3 * (x + 0.5) >= 2.0 * width) return "RIGHT";
    return "CENTER";
}
Follower::Follower(double stop_percent, int confirmations)
    : stop_percent_(stop_percent), confirmations_(confirmations) {
    if (!std::isfinite(stop_percent) || stop_percent <= 0 || stop_percent > 100)
        throw std::invalid_argument("Invalid stop percentage");
    if (confirmations < 1) throw std::invalid_argument("Invalid confirmation count");
}
void Follower::reset() {
    pending_ = "HOLD";
    count_ = 0;
}
Advice Follower::update(const std::optional<Observation>& obs) {
    if (!obs || obs->clipped || !std::isfinite(obs->coverage) ||
        obs->coverage <= 0 || obs->coverage > 100 || !valid_x(obs->x, obs->width)) {
        reset();
        return {};
    }
    if (obs->coverage >= stop_percent_) {
        reset();
        return {"STOP", 0, 0};
    }
    const auto direction = bin_for(obs->x, obs->width);
    if (direction != pending_) {
        pending_ = direction;
        count_ = 0;
    }
    if (count_ < confirmations_) ++count_;
    if (count_ < confirmations_) return {};
    if (direction == "LEFT") return {"LEFT", -15, 0};
    if (direction == "RIGHT") return {"RIGHT", 15, 0};
    return {"FORWARD", 0, 15};
}
}
