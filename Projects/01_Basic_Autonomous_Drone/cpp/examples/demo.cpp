#include "dronevision/flight.hpp"
#include <iostream>
#include <string>

int main(int argc, char** argv) {
    try {
        const int distance = argc > 1 ? std::stoi(argv[1]) : 50;
        const int battery = argc > 2 ? std::stoi(argv[2]) : 80;
        dronevision::MockDrone drone(battery);
        dronevision::first_flight(drone, distance);
        for (const auto& command : drone.commands()) std::cout << command << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
