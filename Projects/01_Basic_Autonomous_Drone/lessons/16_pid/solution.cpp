#include "dronevision/pid.hpp"
#include <iostream>
int main() {
    dronevision::PID controller({10,2,1,100});
    std::cout << controller.step(0.5,0.1) << '\n' << controller.step(0.4,0.1) << '\n';
    controller.reset();
    std::cout << controller.step(0.4,0.1) << '\n';
}
