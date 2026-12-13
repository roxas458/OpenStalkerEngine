#include "ose_loose_import.hpp"
#include "ose_resources.hpp"
#include <android/log.h>
#include <unistd.h>
#include <array>
#include <cerrno>
#include <fstream>
#include <unordered_set>
namespace ose::android {
namespace fs = std::filesystem;
namespace {
constexpr std::uint64_t max_file = 512ull * 1024 * 1024;
constexpr std::uint64_t max_total = 4ull * 1024 * 1024 * 1024;
struct Fd { int value; ~Fd() { if (value >= 0) close(value); } };
}
LooseImport::~LooseImport() {
    if (!directory_.empty()) {
        std::error_code ec;
        fs::remove_all(directory_, ec);
        if (ec) __android_log_write(ANDROID_LOG_WARN, "OpenStalkerEngine", "Loose resource cleanup failed");
    }
}
bool LooseImport::stage(const fs::path& mirror, const std::vector<LooseFile>& files, OpenFile opener) {
    if (files.empty()) return true;
    if (!opener || !directory_.empty() || files.size() > 200000) return false;
    std::unordered_set<std::string> names;
    for (const auto& file : files) {
        const auto expected = resources::loose_path("gamedata/" + file.relative);
        if (!resources::valid_relative(file.source) || !expected || *expected != file.relative ||
            !names.insert(file.relative).second) return false;
    }
    std::error_code ec;
    const auto target = mirror / "ose-gamedata";
    // Never delete an existing directory: it may contain local data or a previous crashed session.
    if (!fs::create_directory(target, ec) || ec) return false;
    directory_ = target;
    std::array<char, 64 * 1024> buffer{};
    for (const auto& file : files) {
        const auto destination = directory_ / fs::u8path(file.relative);
        fs::create_directories(destination.parent_path(), ec);
        if (ec) return false;
        Fd source{opener(file.source.c_str())};
        if (source.value < 0) return false;
        std::ofstream out(destination, std::ios::binary | std::ios::trunc);
        if (!out) return false;
        std::uint64_t file_bytes = 0;
        for (;;) {
            const auto n = read(source.value, buffer.data(), buffer.size());
            if (n < 0 && errno == EINTR) continue;
            if (n < 0) return false;
            if (!n) break;
            const auto count = static_cast<std::uint64_t>(n);
            if (count > max_file - file_bytes || count > max_total - bytes_) return false;
            out.write(buffer.data(), n);
            if (!out) return false;
            file_bytes += count;
            bytes_ += count;
        }
        out.close();
        if (!out) return false;
    }
    std::ofstream marker(directory_ / "android_smoke.txt", std::ios::binary);
    marker << "openxray-android-vfs-smoke-v1\n";
    marker.close();
    return bool(marker);
}
}
