#include "ose_graphics.hpp"
#include <limits>
int main() {
    using namespace ose::graphics;
    if (!valid_rgba8(4,4,64) || valid_rgba8(4,4,63) || rgba8_bytes(0,4) ||
        rgba8_bytes(0xffffffffu,0xffffffffu)) return 1;
    TextureMemory memory;
    if (!memory.add(64) || !memory.add(128) || memory.resident_bytes != 192 ||
        memory.peak_bytes != 192 || memory.texture_count != 2 || !memory.over_budget(191) ||
        memory.over_budget(192)) return 2;
    if (memory.add(std::numeric_limits<std::uint64_t>::max()) || memory.resident_bytes != 192) return 3;
    memory.reset();
    if (memory.resident_bytes || memory.peak_bytes || memory.texture_count) return 4;
    return 0;
}
