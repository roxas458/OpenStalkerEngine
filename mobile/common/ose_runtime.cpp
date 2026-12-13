#include "ose_runtime.hpp"

namespace ose {
GameProfile profile_from_upstream(std::string_view name) noexcept {
    if (name == "SoC") return GameProfile::ShadowOfChernobyl;
    if (name == "CS") return GameProfile::ClearSky;
    if (name == "CoP") return GameProfile::CallOfPripyat;
    return GameProfile::Unknown;
}
const char* profile_id(GameProfile profile) noexcept {
    switch (profile) {
    case GameProfile::ShadowOfChernobyl: return "soc";
    case GameProfile::ClearSky: return "cs";
    case GameProfile::CallOfPripyat: return "cop";
    default: return "unknown";
    }
}
const char* backend_id(GraphicsBackend backend) noexcept {
    switch (backend) {
    case GraphicsBackend::Vulkan: return "vulkan";
    case GraphicsBackend::Metal: return "metal";
    default: return "unknown";
    }
}
NativeSession::NativeSession(SessionInfo info, RuntimeObserver observer) noexcept
    : info_(info), observer_(observer) {
    if (observer_) observer_(info_, SessionEvent::Started, 0);
}
NativeSession::~NativeSession() noexcept {
    if (!finished_ && observer_) observer_(info_, SessionEvent::Interrupted, 0);
}
void NativeSession::finish(int exit_code) noexcept {
    if (finished_) return;
    finished_ = true;
    if (observer_) observer_(info_, SessionEvent::Exited, exit_code);
}
}
