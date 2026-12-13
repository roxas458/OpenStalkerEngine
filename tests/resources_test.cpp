#include "ose_resources.hpp"
int main() {
    using namespace ose::resources;
    if (!valid_relative("gamedata/configs/a.ltx") || valid_relative("../a") ||
        valid_relative("a//b") || valid_relative("a/") || valid_relative("a\\b") ||
        valid_relative("/a") || valid_component("a:b")) return 1;
    if (loose_path("GAMEDATA/Configs/A.LTX").value_or("") != "configs/a.ltx" ||
        loose_path("gamedata/../a") || loose_path("resources/a.db") ||
        loose_path("gamedata/android_smoke.txt")) return 2;
    std::string config = "$fs_root$ = false|false\n$game_data$ = true|true|$fs_root$|gamedata\\\n$game_config$ = true|false|$game_data$|configs\\\n";
    if (!redirect_game_data(config) || config.find("ose-gamedata") == std::string::npos ||
        config.find("$game_config$ = true|false|$game_data$|configs") == std::string::npos) return 3;
    std::string custom = "$game_data$ = true|true|$other$|gamedata\\\n";
    const auto original = custom;
    if (redirect_game_data(custom) || custom != original) return 4;
    std::string duplicate = "$game_data$ = true|true|$fs_root$|gamedata\n$game_data$ = true|true|$fs_root$|gamedata\n";
    if (redirect_game_data(duplicate)) return 5;
    return 0;
}
