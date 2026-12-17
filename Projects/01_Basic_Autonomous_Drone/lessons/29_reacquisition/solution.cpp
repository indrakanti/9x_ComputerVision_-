#include "dronevision/mission.hpp"
#include <iostream>
int main() {
    using namespace dronevision;
    const Waypoint w{"yellow",-1};
    Mission m({w});
    m.start(0);
    Decision d;
    for (int i=1;i<=5;++i) {
        std::optional<Sample> sample;
        if (i!=3) sample=Sample{i,i/10.0,"OBSERVE",Evidence{w,"APPROACH"}};
        d=m.update(i/10.0+0.01,sample);
        std::cout<<d.state<<' '<<d.action<<'\n';
    }
    return d.state=="TRACK"?0:1;
}
