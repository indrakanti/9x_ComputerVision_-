#include <utility>
#include <stdexcept>
std::pair<double,double> center(int x,int y,int w,int h) {
    if(w<=0 || h<=0) throw std::invalid_argument("Invalid size");
    return {x+(w-1)/2.0,y+(h-1)/2.0};
}
