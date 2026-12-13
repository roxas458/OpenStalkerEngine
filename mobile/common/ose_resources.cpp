#include "ose_resources.hpp"
namespace ose::resources {
namespace {
std::string lower(std::string_view value) {
    std::string result(value);
    for (char& c : result) if (c >= 'A' && c <= 'Z') c = char(c - 'A' + 'a');
    return result;
}
std::string_view trim(std::string_view value) {
    const auto first = value.find_first_not_of(" \t\r");
    if (first == std::string_view::npos) return {};
    return value.substr(first, value.find_last_not_of(" \t\r") - first + 1);
}
}
bool valid_component(std::string_view value) noexcept {
    if (value.empty() || value == "." || value == "..") return false;
    for (unsigned char c : value)
        if (c < 32 || c == 127 || c == '/' || c == '\\' || c == ':') return false;
    return true;
}
bool valid_relative(std::string_view value) noexcept {
    while (true) {
        const auto slash = value.find('/');
        if (!valid_component(value.substr(0, slash))) return false;
        if (slash == std::string_view::npos) return true;
        value.remove_prefix(slash + 1);
    }
}
std::optional<std::string> loose_path(std::string_view relative) {
    if (!valid_relative(relative)) return std::nullopt;
    auto path = lower(relative);
    constexpr std::string_view prefix = "gamedata/";
    if (path.compare(0, prefix.size(), prefix) != 0) return std::nullopt;
    path.erase(0, prefix.size());
    if (path == "android_smoke.txt") return std::nullopt;
    return path;
}
bool redirect_game_data(std::string& config) {
    std::string result;
    std::size_t found = 0;
    for (std::size_t start = 0; start < config.size();) {
        const auto end = config.find('\n', start);
        const auto line = std::string_view(config).substr(start, end == std::string::npos ? end : end-start);
        const auto eq = line.find('=');
        if (eq != std::string_view::npos && lower(trim(line.substr(0,eq))) == "$game_data$") {
            ++found;
            auto value = line.substr(eq+1);
            const auto bar1 = value.find('|');
            if (bar1 == std::string_view::npos) return false;
            value.remove_prefix(bar1+1);
            const auto bar2 = value.find('|');
            if (bar2 == std::string_view::npos) return false;
            value.remove_prefix(bar2+1);
            const auto bar3 = value.find('|');
            if (bar3 == std::string_view::npos || lower(trim(value.substr(0,bar3))) != "$fs_root$") return false;
            const auto path = lower(trim(value.substr(bar3+1)));
            if (path != "gamedata" && path != "gamedata\\" && path != "gamedata/") return false;
            result += "$game_data$ = true|true|$fs_root$|ose-gamedata\\";
        } else result.append(line.data(), line.size());
        if (end == std::string::npos) break;
        result += '\n';
        start = end+1;
    }
    if (found != 1) return false;
    config.swap(result);
    return true;
}
}
