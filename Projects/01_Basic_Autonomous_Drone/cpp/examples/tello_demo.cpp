#include "dronevision/tello.hpp"
#include <iostream>

int main(int argc, char** argv) {
    try {
        if (argc != 2) {
            std::cout << "Use --battery for grounded check, or --supervised-flight "
                         "for explicit real flight. No commands sent.\n";
            return 0;
        }
        const std::string mode = argv[1];
        if (mode != "--battery" && mode != "--supervised-flight") return 2;
        dronevision::TelloDrone drone(dronevision::udp_transport());
        if (mode == "--supervised-flight") {
            dronevision::first_flight(drone, 20);
        } else {
            drone.connect();
            std::cout << "Battery: " << drone.get_battery() << "%\n";
            drone.end();
        }
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
