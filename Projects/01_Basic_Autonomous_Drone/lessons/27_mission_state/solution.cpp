#include "dronevision/mission.hpp"
#include <iostream>
int main() {
    using namespace dronevision;
    const Waypoint w{"marker",7};
    Mission m({w});
    m.start(0);
    for (int i=1;i<=4;++i) {
        const auto d=m.update(i/10.0+0.01,Sample{i,i/10.0,"OBSERVE",Evidence{w,"ARRIVED"}});
        std::cout<<d.state<<' '<<d.action<<'\n';
    }
    return m.expected()?1:0;
}
