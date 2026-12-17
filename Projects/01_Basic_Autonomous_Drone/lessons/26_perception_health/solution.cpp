#include "dronevision/frame_health.hpp"
#include <iostream>
int main() {
    dronevision::FrameGate g;
    const bool a=g.accept(1,1,1.05),b=g.accept(1,1.1,1.15),
               c=g.accept(2,1.2,1.6),d=g.accept(2,1.7,1.75);
    std::cout<<a<<' '<<b<<' '<<c<<' '<<d<<'\n';
    return a && !b && !c && d ? 0 : 1;
}
