#include "data_paths.hpp"
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>
namespace fs = std::filesystem;
int main() {
    const auto base = fs::temp_directory_path() / ("xrmobile-test-" +
        std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));
    if (!fs::create_directory(base)) return 1;
    struct Cleanup { fs::path path; ~Cleanup(){ std::error_code ec; fs::remove_all(path, ec); } } cleanup{base};
    const auto root = base / "game";
    fs::create_directories(root / "gamedata");
    std::ofstream(root / "gamedata" / "example.ltx") << "test";
    std::ofstream(base / "outside.txt") << "outside";
    using xrmobile::resolve_asset;
    if (!resolve_asset(root, "gamedata/example.ltx") ||
        resolve_asset(root, "../outside.txt") ||
        resolve_asset(root, "gamedata/../../outside.txt") ||
        resolve_asset(root, "gamedata/missing.ltx") ||
        resolve_asset(root, "gamedata") ||
        resolve_asset(root, "C:/outside.txt") ||
        resolve_asset(root, "/outside.txt") ||
        resolve_asset(root, std::string_view("a\0b", 3))) return 2;
    std::error_code ec;
    fs::create_symlink(base / "outside.txt", root / "link", ec);
    if (!ec && resolve_asset(root, "link")) return 3;
    std::cout << "data path checks passed\n";
    return 0;
}
