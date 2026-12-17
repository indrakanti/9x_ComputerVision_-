#include "dronevision/pid.hpp"
#include <iostream>
int main() {
    dronevision::PID controller({30,0,0});
    for (double e : {-0.5,0.0,0.5,1.0})
        std::cout << controller.step(e,0.1) << '\n';
}
