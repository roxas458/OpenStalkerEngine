#pragma once
#include <string_view>
#include "ose_runtime.hpp"
namespace ose::compatibility {
enum class Target { Android, Desktop, IOS };
enum class Content { Unknown, SoC, CS, CoP, CoC1422, Anomaly, OGSR, Gamma, LostAlpha };
enum class Status { Experimental, UpstreamReference, NotIntegrated };
Content parse_content(std::string_view id) noexcept;
Content from_game_profile(GameProfile profile) noexcept;
Status evaluate(Target target, Content content) noexcept;
const char* status_id(Status status) noexcept;
}
