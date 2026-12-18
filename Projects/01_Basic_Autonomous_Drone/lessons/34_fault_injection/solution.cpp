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
    a.update(2,healthy(2,3),{"LAND",{}});
    auto s=healthy(3,4); s.transport_fault=true;
    const auto d=a.update(3,s);
    require(d.state=="LANDING" && d.action=="OPERATOR_REQUIRED");
    s=healthy(4,5,"GROUND"); s.transport_fault=true;
    require(a.update(4,s).state=="LANDED");
    require(a.update(5,healthy(5,6,"GROUND"),{"TAKEOFF",{}}).action=="WAIT");
}

