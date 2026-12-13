#include "ose_graphics.hpp"
#include <limits>
#include <algorithm>
namespace ose::graphics {
std::optional<std::size_t> rgba8_bytes(std::uint32_t w, std::uint32_t h) noexcept {
    constexpr auto max = std::numeric_limits<std::size_t>::max();
    if (!w || !h || static_cast<std::size_t>(w) > max / 4 / h) return std::nullopt;
    return static_cast<std::size_t>(w) * h * 4;
}
bool valid_rgba8(std::uint32_t w, std::uint32_t h, std::size_t bytes) noexcept {
    const auto expected = rgba8_bytes(w, h);
    return expected && *expected == bytes;
}
bool TextureMemory::add(std::uint64_t bytes) noexcept {
    constexpr auto max = std::numeric_limits<std::uint64_t>::max();
    if (bytes > max - resident_bytes || texture_count == max) return false;
    resident_bytes += bytes;
    peak_bytes = std::max(peak_bytes, resident_bytes);
    ++texture_count;
    return true;
}
}
