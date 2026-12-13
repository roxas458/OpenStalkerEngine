#include "data_paths.hpp"
#include <algorithm>
#include <system_error>

namespace xrmobile {
namespace fs = std::filesystem;
std::optional<fs::path> resolve_asset(const fs::path& root, std::string_view relative) {
    if (relative.empty() || relative.find('\0') != std::string_view::npos ||
        relative.find('\\') != std::string_view::npos ||
        relative.find(':') != std::string_view::npos)
        return std::nullopt;
    const auto rel = fs::u8path(relative.begin(), relative.end());
    if (rel.is_absolute() || rel.has_root_name() || rel.has_root_directory())
        return std::nullopt;
    for (const auto& part : rel)
        if (part == ".." || part == ".") return std::nullopt;
    std::error_code ec;
    const auto base = fs::canonical(root, ec);
    if (ec || !fs::is_directory(base, ec) || ec) return std::nullopt;
    const auto result = fs::canonical(base / rel, ec);
    if (ec || !fs::is_regular_file(result, ec) || ec) return std::nullopt;
    const auto match = std::mismatch(base.begin(), base.end(), result.begin(), result.end());
    if (match.first != base.end()) return std::nullopt;
    return result;
}
}
