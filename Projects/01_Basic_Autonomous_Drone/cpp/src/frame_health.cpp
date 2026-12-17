#include "dronevision/frame_health.hpp"
#include <cmath>
#include <stdexcept>

namespace dronevision {
FrameGate::FrameGate(double max_age):max_age_(max_age) {
    if (!std::isfinite(max_age) || max_age<=0) throw std::invalid_argument("Invalid age");
}
void FrameGate::reset() {
    last_sequence_=-1;
    last_capture_=last_now_=-1;
}
bool FrameGate::accept(std::int64_t sequence,double capture,double now) {
    if (sequence<0 || !std::isfinite(capture) || !std::isfinite(now) ||
        capture<0 || now<capture || now-capture>max_age_ ||
        sequence<=last_sequence_ || capture<=last_capture_ || now<last_now_) return false;
    last_sequence_=sequence;
    last_capture_=capture;
    last_now_=now;
    return true;
}
}
