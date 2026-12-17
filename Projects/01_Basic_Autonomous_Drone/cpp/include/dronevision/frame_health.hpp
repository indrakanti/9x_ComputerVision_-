#pragma once
#include <cstdint>

namespace dronevision {
class FrameGate {
public:
    explicit FrameGate(double max_age=0.25);
    void reset();
    bool accept(std::int64_t sequence,double capture,double now);
private:
    double max_age_;
    std::int64_t last_sequence_=-1;
    double last_capture_=-1, last_now_=-1;
};
}
