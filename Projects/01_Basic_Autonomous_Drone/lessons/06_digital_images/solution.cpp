#include <cstdint>
#include <limits>
#include <stdexcept>

std::int64_t image_bytes(int width, int height) {
    if (width <= 0 || height <= 0) throw std::invalid_argument("Invalid dimensions");
    const auto pixels = static_cast<std::int64_t>(width) * height;
    if (pixels > std::numeric_limits<std::int64_t>::max() / 3)
        throw std::overflow_error("Byte count overflow");
    return pixels * 3;
}
