#include <optional>
#include <string>
std::string decide(std::optional<double> coverage,bool clipped=false) {
    if(!coverage || clipped || !(*coverage>0 && *coverage<=100)) return "HOLD";
    return *coverage>=30 ? "STOP" : "APPROACH";
}
