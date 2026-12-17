#include "dronevision/follow.hpp"
#include <iostream>

int main() {
    for (int x : {0,4,8})
        std::cout << dronevision::normalized_error(x,9) << '\n';
}
