#include "dronevision/tello.hpp"
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    try {
        const auto port = static_cast<unsigned short>(std::stoi(argv[1]));
        auto transport = dronevision::udp_transport("127.0.0.1", port, 1000);
        if (transport->exchange("command") != "ok") return 1;
        // Server sends no further response; prove a bounded timeout.
        try { transport->exchange("battery?"); }
        catch (const std::runtime_error&) { return 0; }
        return 3;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
