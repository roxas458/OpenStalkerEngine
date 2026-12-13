#include "ose_android_runtime.hpp"
#include "ose_compatibility.hpp"
#include <android/log.h>

namespace ose::android {
void log_runtime_event(const SessionInfo& info, SessionEvent event, int exit_code) noexcept {
    constexpr auto tag = "OpenStalkerEngine";
    switch (event) {
    case SessionEvent::Started:
        __android_log_print(ANDROID_LOG_INFO, tag, "native session started: profile=%s renderer=%s archives=%zu",
                            profile_id(info.profile), backend_id(info.backend), info.mounted_archives);
        __android_log_print(ANDROID_LOG_INFO, tag, "OSE base-game compatibility: %s (mod identity unverified)",
            compatibility::status_id(compatibility::evaluate(compatibility::Target::Android, compatibility::from_game_profile(info.profile))));
        break;
    case SessionEvent::Exited:
        __android_log_print(exit_code == 0 ? ANDROID_LOG_INFO : ANDROID_LOG_ERROR,
                            tag, "native session exited: code=%d", exit_code);
        break;
    case SessionEvent::Interrupted:
        __android_log_write(ANDROID_LOG_WARN, tag, "native session scope ended without a return code");
        break;
    }
}
}
