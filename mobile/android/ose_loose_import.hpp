#pragma once
#include <filesystem>
#include <string>
#include <vector>
#include <cstdint>
namespace ose::android {
struct LooseFile { std::string source; std::string relative; };
using OpenFile = int (*)(const char*);
class LooseImport {
public:
    LooseImport() = default;
    ~LooseImport();
    LooseImport(const LooseImport&) = delete;
    LooseImport& operator=(const LooseImport&) = delete;
    bool stage(const std::filesystem::path& mirror, const std::vector<LooseFile>& files, OpenFile opener);
    std::uint64_t bytes() const noexcept { return bytes_; }
private:
    std::filesystem::path directory_;
    std::uint64_t bytes_ = 0;
};
}
