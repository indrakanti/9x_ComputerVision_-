#include "dronevision/safety.hpp"
#include <stdexcept>
using namespace dronevision;
Status healthy(double t,std::int64_t n,const std::string& flight="AIRBORNE") {
    return {80,t,t,flight,n,t,true,true,true,false,false};
}
void require(bool value) {
    if (!value) throw std::runtime_error("Unexpected supervisor decision");
}
int main() {
    Supervisor a;
    a.update(0,healthy(0,1,"GROUND"),{"TAKEOFF",{}});
    a.update(1,healthy(1,2));
    require(a.update(2,healthy(2,3),{"LAND",{}}).action=="LAND");
    auto s=healthy(3,4,"GROUND"); s.telemetry_at=2;
    require(a.update(3,s).state=="LANDING");
    require(a.update(4,healthy(4,5,"GROUND")).state=="LANDED");
}
