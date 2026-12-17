#include "dronevision/frame_health.hpp"
#include <iostream>
#include <limits>
#include <stdexcept>
static void require(bool ok) {
    if (!ok) throw std::runtime_error("Frame gate assertion failed");
}
int main() {
    try {
        dronevision::FrameGate g;
        require(g.accept(1,10,10.05));
        require(!g.accept(1,10.1,10.15));
        require(!g.accept(2,10,10.05));
        require(!g.accept(2,10.1,10.5));
        require(!g.accept(2,10.2,10.1));
        require(!g.accept(2,std::numeric_limits<double>::quiet_NaN(),10.2));
        require(g.accept(2,10.2,10.25));
        require(!g.accept(3,10.21,10.22));
        g.reset();
        require(g.accept(0,1,1.1));
        std::cout<<"Frame gate passed\n";
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
