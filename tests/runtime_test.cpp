#include "ose_runtime.hpp"
#include <stdexcept>
#include <string_view>

namespace {
ose::SessionEvent events[4]{};
int count = 0;
int code = 0;
ose::SessionInfo seen{};
void observe(const ose::SessionInfo& info, ose::SessionEvent event, int result) noexcept {
    if (count < 4) events[count] = event;
    ++count;
    seen = info;
    code = result;
}
}
int main() {
    using namespace ose;
    if (profile_from_upstream("SoC") != GameProfile::ShadowOfChernobyl ||
        profile_from_upstream("CS") != GameProfile::ClearSky ||
        profile_from_upstream("CoP") != GameProfile::CallOfPripyat ||
        profile_from_upstream("Anomaly") != GameProfile::Unknown ||
        std::string_view(profile_id(GameProfile::ClearSky)) != "cs" ||
        std::string_view(backend_id(GraphicsBackend::Metal)) != "metal") return 1;
    const SessionInfo info{GameProfile::CallOfPripyat, GraphicsBackend::Vulkan, 4};
    const int result = run_native(info, observe, [] { return 7; });
    if (result != 7 || count != 2 || code != 7 ||
        events[0] != SessionEvent::Started || events[1] != SessionEvent::Exited ||
        seen.profile != info.profile || seen.backend != info.backend ||
        seen.mounted_archives != 4) return 2;
    count = 0;
    try {
        run_native(info, observe, []() -> int { throw std::runtime_error("test"); });
        return 3;
    } catch (const std::runtime_error&) {}
    if (count != 2 || events[0] != SessionEvent::Started ||
        events[1] != SessionEvent::Interrupted) return 4;
    count = 0;
    {
        NativeSession session(info, observe);
        session.finish(0);
        session.finish(9);
    }
    if (count != 2 || code != 0) return 5;
    return run_native(info, nullptr, [] { return 0; });
}
