#pragma once
#include <cstddef>
#include <cstdint>
#include <optional>

namespace ose::graphics {
// Common texture upload contract for tightly packed RGBA8 pixels.
std::optional<std::size_t> rgba8_bytes(std::uint32_t width, std::uint32_t height) noexcept;
bool valid_rgba8(std::uint32_t width, std::uint32_t height, std::size_t bytes) noexcept;

struct TextureMemory {
    std::uint64_t resident_bytes = 0;
    std::uint64_t peak_bytes = 0;
    std::uint64_t texture_count = 0;
    bool add(std::uint64_t bytes) noexcept;
    void reset() noexcept { resident_bytes = 0; peak_bytes = 0; texture_count = 0; }
    bool over_budget(std::uint64_t budget) const noexcept { return resident_bytes > budget; }
};
constexpr std::uint64_t texture_warning_budget = 256ull * 1024 * 1024;

// A minimal shared vertex layout for portable forward-renderer prototypes.
struct Vertex {
    float position[3];
    float normal[3];
    float uv[2];
};
static_assert(sizeof(Vertex) == 8 * sizeof(float), "Unexpected vertex layout");
}
