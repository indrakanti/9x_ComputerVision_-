#include "dronevision/follow.hpp"
#include <iostream>

int main() {
    dronevision::Follower follower(30,3);
    const dronevision::Observation target{80,100,5};
    for (int i=0; i<6; ++i) {
        const auto obs = i==2 ? std::nullopt : std::optional<dronevision::Observation>(target);
        std::cout << follower.update(obs).action << '\n';
    }
}
