#include "dronevision/pid.hpp"
#include <iostream>
#include <vector>
int main() {
    dronevision::SmoothFollower follower;
    const dronevision::Observation right{80,100,5};
    for (const auto& frame : std::vector<std::optional<dronevision::Observation>>{
            right,right,std::nullopt,right}) {
        const auto a=follower.update(frame,0.1);
        std::cout << a.action << ' ' << a.lateral << ' ' << a.forward << '\n';
    }
}
