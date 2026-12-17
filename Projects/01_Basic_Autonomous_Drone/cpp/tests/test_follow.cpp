#include "dronevision/follow.hpp"
#include <iostream>
#include <limits>
#include <stdexcept>

static void require(bool ok) {
    if (!ok) throw std::runtime_error("Follower assertion failed");
}
int main() {
    try {
        using namespace dronevision;
        for (int x = 0; x < 9; ++x)
            require(bin_for(x,9) == (x < 3 ? "LEFT" : x < 6 ? "CENTER" : "RIGHT"));
        require(bin_for(0,1) == "CENTER" && normalized_error(4,9) == 0);
        require(bin_for(2.5,9) == "CENTER" && bin_for(5.5,9) == "RIGHT");
        Follower f;
        const Observation right{80,100,5}, left{10,100,5}, center{50,100,5};
        require(f.update(right).action == "HOLD");
        require(f.update(right).lateral == 15);
        require(f.update(std::nullopt).lateral == 0);
        require(f.update(right).action == "HOLD");
        require(f.update(right).lateral == 15);
        require(f.update(left).action == "HOLD");
        require(f.update(left).lateral == -15);
        require(f.update(center).action == "HOLD");
        require(f.update(center).forward == 15);
        require(f.update(Observation{50,100,30}).action == "STOP");
        require(f.update(Observation{10,100,5,true}).action == "HOLD");
        require(f.update(Observation{-1,100,5}).action == "HOLD");
        require(f.update(Observation{0,0,5}).action == "HOLD");
        require(f.update(Observation{0,100,std::numeric_limits<double>::infinity()}).action
                == "HOLD");
        require(f.update(Observation{0,100,0}).action == "HOLD");
        require(f.update(Observation{0,100,101}).action == "HOLD");
        bool rejected = false;
        try { Follower invalid(0); } catch (const std::invalid_argument&) { rejected = true; }
        require(rejected);
        std::cout << "Follower tests passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
