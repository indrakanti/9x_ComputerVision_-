#include "dronevision/markers.hpp"
#include <cmath>
#include <iostream>
int main() {
    const auto [c,rms]=dronevision::synthetic_calibration();
    std::cout<<c.matrix<<'\n'<<rms<<'\n';
    return (std::abs(c.matrix.at<double>(0,0)-600)<2 && rms<0.01) ? 0 : 1;
}
