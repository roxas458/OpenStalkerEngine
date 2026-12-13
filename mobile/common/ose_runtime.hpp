#pragma once
#include <cstddef>
#include <string_view>
#include <utility>

namespace ose {
enum class GameProfile { Unknown, ShadowOfChernobyl, ClearSky, CallOfPripyat };
enum class GraphicsBackend { Vulkan, Metal };
enum class SessionEvent { Started, Exited, Interrupted };

struct SessionInfo {
    GameProfile profile;
    GraphicsBackend backend;
    std::size_t mounted_archives;
};

GameProfile profile_from_upstream(std::string_view name) noexcept;
const char* profile_id(GameProfile profile) noexcept;
const char* backend_id(GraphicsBackend backend) noexcept;

// Observers must not throw, retain the info reference, or change engine state.
using RuntimeObserver = void (*)(const SessionInfo&, SessionEvent, int) noexcept;

class NativeSession {
public:
    NativeSession(SessionInfo info, RuntimeObserver observer) noexcept;
    ~NativeSession() noexcept;
    NativeSession(const NativeSession&) = delete;
    NativeSession& operator=(const NativeSession&) = delete;
    void finish(int exit_code) noexcept;
private:
    SessionInfo info_;
    RuntimeObserver observer_;
    bool finished_ = false;
};

// Keep the upstream entry point, exit code and exception propagation intact.
template<class Entry>
int run_native(SessionInfo info, RuntimeObserver observer, Entry&& entry) {
    NativeSession session(info, observer);
    const int result = std::forward<Entry>(entry)();
    session.finish(result);
    return result;
}
}
