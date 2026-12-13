#pragma once
#include <filesystem>
#include <optional>
#include <string_view>

namespace xrmobile {
// Resolve a pre-existing, relative asset path beneath a materialized data root.
// Not an Android SAF URI resolver or a race-proof security sandbox.
std::optional<std::filesystem::path> resolve_asset(
    const std::filesystem::path& root, std::string_view relative);
}
