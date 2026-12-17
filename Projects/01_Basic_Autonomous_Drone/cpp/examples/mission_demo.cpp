#include "dronevision/mission.hpp"
#include <iostream>
#include <stdexcept>

using namespace dronevision;
static void print(const std::string& name,const Decision& d) {
    std::cout<<name<<','<<d.state<<','<<d.waypoint<<','<<d.action<<','<<d.reason<<'\n';
}
static void feed(Mission& m,const std::string& name,int seq,const std::string& action="",
                 std::optional<Waypoint> landmark=std::nullopt,const std::string& hazard="OBSERVE") {
    const double now=seq/10.0+0.01;
    std::optional<Evidence> evidence;
    if (!action.empty()) {
        if (!landmark) landmark=m.expected();
        if (landmark) evidence=Evidence{*landmark,action};
    }
    print(name,m.update(now,Sample{seq,now-0.01,hazard,evidence}));
}
int main(int argc,char** argv) {
    try {
        if (argc>2) throw std::invalid_argument("Use optional route path");
        const std::vector<Waypoint> route=argc==2?load_route(argv[1]):
            std::vector<Waypoint>{{"marker",7},{"yellow",-1},{"marker",8}};
        Mission m(route);
        print("nominal",m.start(0));
        int seq=0;
        for (std::size_t i=0;i<route.size();++i)
            for (const std::string action:{"APPROACH","APPROACH","LEFT","ARRIVED","ARRIVED"})
                feed(m,"nominal",++seq,action);
        print("nominal",m.update(seq/10.0+0.1));
        Mission recovery(route);
        print("recovery",recovery.start(0));
        seq=0;
        for (const std::string action:{"APPROACH","APPROACH","ARRIVED","",
                                      "APPROACH","APPROACH","ARRIVED","ARRIVED"})
            feed(recovery,"recovery",++seq,action);
        Mission wrong(route);
        wrong.start(0);
        const Waypoint other=route[0]!=Waypoint{"marker",49}?Waypoint{"marker",49}:Waypoint{"yellow",-1};
        feed(wrong,"wrong",1,"ARRIVED",other);
        feed(wrong,"wrong",2,"ARRIVED",other);
        feed(wrong,"hazard",3,"",std::nullopt,"STOP_RED");
        feed(wrong,"hazard",4,"APPROACH");
        Mission timeout(route,90,20,1);
        timeout.start(0);
        feed(timeout,"timeout",1,"APPROACH");
        feed(timeout,"timeout",2,"APPROACH");
        feed(timeout,"timeout",3);
        print("timeout",timeout.update(1.4));
        Mission duplicate(route);
        duplicate.start(0);
        feed(duplicate,"duplicate",1,"APPROACH");
        feed(duplicate,"duplicate",1,"APPROACH");
        feed(duplicate,"duplicate",2,"APPROACH");
        print("clock",duplicate.update(0));
        return 0;
    } catch (const std::exception& e) {
        std::cerr<<e.what()<<'\n'; return 1;
    }
}
