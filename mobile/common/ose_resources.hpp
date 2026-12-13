#pragma once
#include <string>
#include <string_view>
#include <optional>
namespace ose::resources {
// A provider path component must not be a separator, traversal or control character.
bool valid_component(std::string_view value) noexcept;
bool valid_relative(std::string_view value) noexcept;
// Returns the lower-case ASCII relative path under a conventional gamedata directory.
// Other paths and the engine-owned marker are rejected.
std::optional<std::string> loose_path(std::string_view relative);
// Redirect only the conventional $game_data$ alias; custom root layouts fail closed.
bool redirect_game_data(std::string& config);
}
