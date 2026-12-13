#pragma once
#include "ose_runtime.hpp"

namespace ose::android {
void log_runtime_event(const SessionInfo& info, SessionEvent event, int exit_code) noexcept;
}
