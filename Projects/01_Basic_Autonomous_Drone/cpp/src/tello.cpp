#include "dronevision/tello.hpp"
#include <algorithm>
#include <stdexcept>
#include <utility>

namespace dronevision {
TelloDrone::TelloDrone(std::unique_ptr<CommandTransport> transport)
    : transport_(std::move(transport)) {
    if (!transport_) throw std::invalid_argument("Missing transport");
}
void TelloDrone::require_connected() const {
    if (!connected_) throw std::logic_error("Connect first");
}
void TelloDrone::expect_ok(const std::string& command) {
    if (transport_->exchange(command) != "ok")
        throw std::runtime_error("Tello rejected: " + command);
}
void TelloDrone::connect() {
    expect_ok("command");
    connected_ = true;
}
int TelloDrone::get_battery() {
    require_connected();
    const auto response = transport_->exchange("battery?");
    if (response.empty() || response.size() > 3 ||
        !std::all_of(response.begin(), response.end(),
                     [](char c) { return c >= '0' && c <= '9'; }))
        throw std::runtime_error("Invalid battery response");
    const int value = std::stoi(response);
    if (value > 100) throw std::runtime_error("Invalid battery range");
    return value;
}
void TelloDrone::takeoff() {
    require_connected();
    if (flight_uncertain_) throw std::logic_error("Already airborne or uncertain");
    if (get_battery() < 30) throw std::runtime_error("Battery below classroom limit");
    flight_uncertain_ = true;
    expect_ok("takeoff");
}
void TelloDrone::move_forward(int distance) {
    require_connected();
    if (!flight_uncertain_ || distance < 20 || distance > 50)
        throw std::invalid_argument("Require takeoff and 20-50 cm");
    expect_ok("forward " + std::to_string(distance));
}
void TelloDrone::land() {
    require_connected();
    if (flight_uncertain_) {
        expect_ok("land");
        flight_uncertain_ = false;
    }
}
void TelloDrone::stream_on() {
    require_connected();
    streaming_ = true;
    expect_ok("streamon");
}
void TelloDrone::stream_off() {
    require_connected();
    if (streaming_) {
        expect_ok("streamoff");
        streaming_ = false;
    }
}
void TelloDrone::end() {
    if (!connected_) return;
    // A failed landing must remain visible; do not claim the aircraft is grounded.
    if (flight_uncertain_) land();
    if (streaming_) stream_off();
    connected_ = false;
}
}
