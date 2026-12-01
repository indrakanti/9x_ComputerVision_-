#include "dronevision/flight.hpp"
#include <iostream>
#include <stdexcept>

using namespace dronevision;
void require(bool value) {
    if (!value) throw std::runtime_error("Test assertion failed");
}
template<class F> void rejects(F f) {
    bool caught = false;
    try { f(); } catch (const std::exception&) { caught = true; }
    require(caught);
}
class FailedMove : public MockDrone {
    void move_forward(int) override { throw std::runtime_error("move failed"); }
};
class FailedTakeoff : public MockDrone {
    void takeoff() override {
        MockDrone::takeoff();
        throw std::runtime_error("response lost");
    }
};
int main() {
    try {
        require(target_percentage(3, 10) == 30);
        rejects([] { target_percentage(1, 0); });
        MockDrone ok;
        first_flight(ok);
        require(ok.commands() == std::vector<std::string>{
            "connect", "takeoff", "forward 50", "land", "end"});
        require(!ok.connected() && !ok.airborne());
        MockDrone low(20);
        rejects([&] { first_flight(low); });
        require(low.commands() == std::vector<std::string>{"connect", "end"});
        MockDrone invalid;
        rejects([&] { first_flight(invalid, 10); });
        require(invalid.commands().empty());
        FailedMove move;
        rejects([&] { first_flight(move); });
        require(move.commands() == std::vector<std::string>{"connect", "takeoff", "land", "end"});
        FailedTakeoff takeoff;
        rejects([&] { first_flight(takeoff); });
        require(takeoff.commands() == move.commands());
        require(!move.airborne() && !takeoff.airborne());
        std::cout << "All flight checks passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
