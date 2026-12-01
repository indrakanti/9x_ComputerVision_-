#include "dronevision/flight.hpp"
#include <exception>
#include <stdexcept>

namespace dronevision {
double target_percentage(int target, int total) {
    if (total <= 0 || target < 0 || target > total)
        throw std::invalid_argument("Invalid pixel counts");
    return 100.0 * target / total;
}
void MockDrone::connect() {
    connected_ = true;
    commands_.push_back("connect");
}
int MockDrone::get_battery() {
    if (!connected_) throw std::runtime_error("Connect first");
    return battery_;
}
void MockDrone::takeoff() {
    if (!connected_ || airborne_) throw std::runtime_error("Invalid takeoff state");
    airborne_ = true;
    commands_.push_back("takeoff");
}
void MockDrone::move_forward(int distance) {
    if (!airborne_ || distance < 20 || distance > 500)
        throw std::invalid_argument("Require airborne state and 20-500 cm");
    commands_.push_back("forward " + std::to_string(distance));
}
void MockDrone::land() {
    airborne_ = false;
    commands_.push_back("land");
}
void MockDrone::end() {
    connected_ = false;
    commands_.push_back("end");
}
void first_flight(Drone& drone, int distance) {
    if (distance < 20 || distance > 50)
        throw std::invalid_argument("First-flight distance must be 20-50 cm");
    bool attempted = false;
    std::exception_ptr error;
    try {
        drone.connect();
        const int battery = drone.get_battery();
        if (battery < 30 || battery > 100) throw std::runtime_error("Battery invalid");
        attempted = true;
        drone.takeoff();
        drone.move_forward(distance);
    } catch (...) { error = std::current_exception(); }
    try {
        if (attempted) drone.land();
    } catch (...) { if (!error) error = std::current_exception(); }
    try {
        drone.end();
    } catch (...) { if (!error) error = std::current_exception(); }
    if (error) std::rethrow_exception(error);
}
}
