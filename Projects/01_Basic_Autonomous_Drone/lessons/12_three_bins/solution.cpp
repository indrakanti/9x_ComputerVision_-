#include "dronevision/follow.hpp"
#include <iostream>

int main() {
    for (int x = 0; x < 9; ++x)
        std::cout << x << ' ' << dronevision::bin_for(x,9) << '\n';
}
