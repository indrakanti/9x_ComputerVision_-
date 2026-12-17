#include "dronevision/mission.hpp"
#include <iostream>
int main(int argc,char** argv) {
    const auto route=dronevision::load_route(argc==2?argv[1]:"configs/practice_route.txt");
    for (const auto& w:route) std::cout<<w.kind<<' '<<w.marker_id<<'\n';
    return route.size()==3?0:1;
}
