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
    auto s=healthy(0,1,"GROUND"); s.battery=39;
    require(a.update(0,s,{"TAKEOFF",{}}).action=="WAIT");
    require(a.update(1,healthy(1,2,"GROUND"),{"TAKEOFF",{}}).action=="TAKEOFF");
}
